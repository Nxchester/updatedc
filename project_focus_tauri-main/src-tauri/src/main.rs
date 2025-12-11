// Prevents additional console window on Windows in release, DO NOT REMOVE!!
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::sync::Mutex;
use std::time::Duration;
use std::thread;
use tauri_plugin_shell::process::CommandChild;
use serde::{Deserialize, Serialize};

struct AppState {
    monitor_process: Mutex<Option<CommandChild>>,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
struct Activity {
    id: String,
    title: String,
    start: String,
    end: String,
    activity_type: String,
    description: Option<String>,
    completed: bool,
}

#[tauri::command]
async fn start_monitoring(app: tauri::AppHandle, state: tauri::State<'_, AppState>) -> Result<String, String> {
    use tauri_plugin_shell::ShellExt;
    
    let mut monitor = state.monitor_process.lock().unwrap();
    
    if monitor.is_some() {
        return Ok("Monitoring already running".to_string());
    }

    // En desarrollo, usar Python directamente para reflejar cambios en tiempo real
    #[cfg(debug_assertions)]
    {
        use std::env;
        let project_root = env::current_dir()
            .map_err(|e| format!("Failed to get current dir: {}", e))?
            .parent()
            .ok_or("Failed to get parent directory")?
            .to_path_buf();
        
        let python_cmd = app.shell().command("python")
            .current_dir(&project_root)
            .args(["backend/monitor.py"]);
        
        let (mut rx, child) = python_cmd
            .spawn()
            .map_err(|e| format!("Failed to spawn monitor: {}", e))?;

        // Spawn a task to handle output
        let app_handle = app.clone();
        tauri::async_runtime::spawn(async move {
            while let Some(event) = rx.recv().await {
                match event {
                    tauri_plugin_shell::process::CommandEvent::Stdout(line) => {
                        let line_str = String::from_utf8_lossy(&line);
                        println!("Monitor stdout: {}", line_str);
                        if line_str.starts_with("DISTRACTION:") {
                            let app_name = line_str.replace("DISTRACTION:", "").trim().to_string();
                            let _ = show_distraction_alert(app_handle.clone(), app_name).await;
                        }
                    }
                    tauri_plugin_shell::process::CommandEvent::Stderr(line) => {
                        eprintln!("Monitor stderr: {}", String::from_utf8_lossy(&line));
                    }
                    _ => {}
                }
            }
        });
        
        *monitor = Some(child);
        return Ok("Monitoring started (dev mode)".to_string());
    }

    // En producción, usar el sidecar compilado
    #[cfg(not(debug_assertions))]
    {
        let sidecar_command = app.shell().sidecar("monitor")
            .map_err(|e| format!("Failed to create sidecar command: {}", e))?;
        
        let (mut rx, child) = sidecar_command
            .spawn()
            .map_err(|e| format!("Failed to spawn sidecar: {}", e))?;

        let app_handle = app.clone();
        tauri::async_runtime::spawn(async move {
            while let Some(event) = rx.recv().await {
                match event {
                    tauri_plugin_shell::process::CommandEvent::Stdout(line) => {
                        let line_str = String::from_utf8_lossy(&line);
                        println!("Monitor stdout: {}", line_str);
                        if line_str.starts_with("DISTRACTION:") {
                            let app_name = line_str.replace("DISTRACTION:", "").trim().to_string();
                            let _ = show_distraction_alert(app_handle.clone(), app_name).await;
                        }
                    }
                    tauri_plugin_shell::process::CommandEvent::Stderr(line) => {
                        eprintln!("Monitor stderr: {}", String::from_utf8_lossy(&line));
                    }
                    _ => {}
                }
            }
        });
        
        *monitor = Some(child);
        Ok("Monitoring started".to_string())
    }
}

#[tauri::command]
async fn stop_monitoring(state: tauri::State<'_, AppState>) -> Result<String, String> {
    let mut monitor = state.monitor_process.lock().unwrap();
    
    if let Some(child) = monitor.take() {
        // Intentar terminar el proceso gracefully
        // En Windows, kill() envía SIGTERM, que Python puede manejar con KeyboardInterrupt
        child.kill().map_err(|e| format!("Failed to stop monitor: {}", e))?;
        
        // Esperar un momento para que el proceso termine y guarde datos
        thread::sleep(Duration::from_millis(500));
        
        Ok("Monitoring stopped and data saved".to_string())
    } else {
        Ok("Monitoring was not running".to_string())
    }
}

#[tauri::command]
async fn get_app_stats() -> Result<serde_json::Value, String> {
    use std::process::Command;
    use std::env;
    
    // Obtener la ruta al Python del venv si existe, sino usar python del sistema
    let python_cmd = if cfg!(target_os = "windows") {
        "python"
    } else {
        "python3"
    };
    
    // Ejecutar desde el directorio raíz del proyecto (un nivel arriba de src-tauri)
    let project_root = env::current_dir()
        .map_err(|e| format!("Failed to get current dir: {}", e))?
        .parent()
        .ok_or("Failed to get parent directory")?
        .to_path_buf();
    
    let output = Command::new(python_cmd)
        .current_dir(&project_root)
        .arg("backend/stats.py")
        .arg("get_stats")
        .output()
        .map_err(|e| format!("Failed to get stats: {}", e))?;
    
    let stdout = String::from_utf8_lossy(&output.stdout);
    // Tomar la última línea del output (en caso de prints duplicados)
    let result = stdout.lines().last().unwrap_or("");
    serde_json::from_str(result).map_err(|e| format!("Failed to parse stats: {}", e))
}

#[tauri::command]
async fn get_running_apps() -> Result<serde_json::Value, String> {
    use std::process::Command;
    use std::env;
    
    let python_cmd = if cfg!(target_os = "windows") {
        "python"
    } else {
        "python3"
    };
    
    let project_root = env::current_dir()
        .map_err(|e| format!("Failed to get current dir: {}", e))?
        .parent()
        .ok_or("Failed to get parent directory")?
        .to_path_buf();
    
    let output = Command::new(python_cmd)
        .current_dir(&project_root)
        .arg("backend/stats.py")
        .arg("get_running_apps")
        .output()
        .map_err(|e| format!("Failed to get running apps: {}", e))?;
    
    let stdout = String::from_utf8_lossy(&output.stdout);
    // Tomar la última línea del output (en caso de prints duplicados)
    let result = stdout.lines().last().unwrap_or("");
    serde_json::from_str(result).map_err(|e| format!("Failed to parse apps: {}", e))
}

#[tauri::command]
async fn get_app_config() -> Result<serde_json::Value, String> {
    use std::process::Command;
    use std::env;
    
    let python_cmd = if cfg!(target_os = "windows") {
        "python"
    } else {
        "python3"
    };
    
    let project_root = env::current_dir()
        .map_err(|e| format!("Failed to get current dir: {}", e))?
        .parent()
        .ok_or("Failed to get parent directory")?
        .to_path_buf();
    
    let output = Command::new(python_cmd)
        .current_dir(&project_root)
        .arg("backend/stats.py")
        .arg("get_app_config")
        .output()
        .map_err(|e| format!("Failed to get app config: {}", e))?;
    
    let stdout = String::from_utf8_lossy(&output.stdout);
    // Tomar la última línea del output (en caso de prints duplicados)
    let result = stdout.lines().last().unwrap_or("");
    serde_json::from_str(result).map_err(|e| format!("Failed to parse config: {}", e))
}

#[tauri::command]
async fn set_app_classification(process_name: String, app_name: String, classification: String) -> Result<serde_json::Value, String> {
    use std::process::Command;
    use std::env;
    
    let python_cmd = if cfg!(target_os = "windows") {
        "python"
    } else {
        "python3"
    };
    
    let action = match classification.as_str() {
        "productive" => "set_productive",
        "distraction" => "set_distraction",
        "neutral" => "set_neutral",
        _ => return Err("Invalid classification".to_string()),
    };
    
    let project_root = env::current_dir()
        .map_err(|e| format!("Failed to get current dir: {}", e))?
        .parent()
        .ok_or("Failed to get parent directory")?
        .to_path_buf();
    
    let output = Command::new(python_cmd)
        .current_dir(&project_root)
        .arg("backend/stats.py")
        .arg(action)
        .arg(&process_name)
        .arg(&app_name)
        .output()
        .map_err(|e| format!("Failed to set classification: {}", e))?;
    
    let stdout = String::from_utf8_lossy(&output.stdout);
    let result = stdout.lines().last().unwrap_or("");
    serde_json::from_str(result).map_err(|e| format!("Failed to parse response: {}", e))
}

#[tauri::command]
async fn reset_all_data() -> Result<serde_json::Value, String> {
    use std::process::Command;
    use std::env;
    
    let python_cmd = if cfg!(target_os = "windows") {
        "python"
    } else {
        "python3"
    };
    
    let project_root = env::current_dir()
        .map_err(|e| format!("Failed to get current dir: {}", e))?
        .parent()
        .ok_or("Failed to get parent directory")?
        .to_path_buf();
    
    let output = Command::new(python_cmd)
        .current_dir(&project_root)
        .arg("backend/stats.py")
        .arg("reset_data")
        .output()
        .map_err(|e| format!("Failed to reset data: {}", e))?;
    
    let stdout = String::from_utf8_lossy(&output.stdout);
    let result = stdout.lines().last().unwrap_or("");
    serde_json::from_str(result).map_err(|e| format!("Failed to parse response: {}", e))
}

#[tauri::command]
async fn show_distraction_alert(app: tauri::AppHandle, app_name: String) -> Result<(), String> {
    use tauri_plugin_notification::NotificationExt;
    
    // Reproducir sonido de notificación en Windows
    #[cfg(target_os = "windows")]
    {
        use std::process::Command;
        // Usar el sonido de notificación del sistema
        let _ = Command::new("powershell")
            .args(&["-c", "(New-Object Media.SoundPlayer 'C:\\Windows\\Media\\Windows Notify System Generic.wav').PlaySync()"])
            .spawn();
    }
    
    app.notification()
        .builder()
        .title("¡Alerta de Distracción!")
        .body(format!("Hey! estás utilizando {}. Esta app puede distraerte!", app_name))
        .show()
        .map_err(|e| format!("Failed to show notification: {}", e))?;
    
    Ok(())
}

#[tauri::command]
async fn initialize_data() -> Result<String, String> {
    use std::process::Command;
    use std::env;
    
    let python_cmd = if cfg!(target_os = "windows") {
        "python"
    } else {
        "python3"
    };
    
    let project_root = env::current_dir()
        .map_err(|e| format!("Failed to get current dir: {}", e))?
        .parent()
        .ok_or("Failed to get parent directory")?
        .to_path_buf();
    
    // Ejecutar get_app_config para forzar la inicialización de archivos
    let output = Command::new(python_cmd)
        .current_dir(&project_root)
        .arg("backend/stats.py")
        .arg("get_app_config")
        .output()
        .map_err(|e| format!("Failed to initialize data: {}", e))?;
    
    if output.status.success() {
        Ok("Data files initialized".to_string())
    } else {
        let stderr = String::from_utf8_lossy(&output.stderr);
        Err(format!("Failed to initialize: {}", stderr))
    }
}

#[tauri::command]
async fn save_activities(activities: Vec<Activity>) -> Result<String, String> {
    use std::fs;
    use std::env;
    
    let project_root = env::current_dir()
        .map_err(|e| format!("Failed to get current dir: {}", e))?
        .parent()
        .ok_or("Failed to get parent directory")?
        .to_path_buf();
    
    let data_dir = project_root.join("backend").join("data");
    fs::create_dir_all(&data_dir)
        .map_err(|e| format!("Failed to create data directory: {}", e))?;
    
    let activities_file = data_dir.join("activities.json");
    let json = serde_json::to_string_pretty(&activities)
        .map_err(|e| format!("Failed to serialize activities: {}", e))?;
    
    fs::write(activities_file, json)
        .map_err(|e| format!("Failed to write activities file: {}", e))?;
    
    Ok("Activities saved successfully".to_string())
}

#[tauri::command]
async fn load_activities() -> Result<Vec<Activity>, String> {
    use std::fs;
    use std::env;
    
    let project_root = env::current_dir()
        .map_err(|e| format!("Failed to get current dir: {}", e))?
        .parent()
        .ok_or("Failed to get parent directory")?
        .to_path_buf();
    
    let activities_file = project_root.join("backend").join("data").join("activities.json");
    
    if !activities_file.exists() {
        return Ok(Vec::new());
    }
    
    let json = fs::read_to_string(activities_file)
        .map_err(|e| format!("Failed to read activities file: {}", e))?;
    
    let activities: Vec<Activity> = serde_json::from_str(&json)
        .map_err(|e| format!("Failed to parse activities: {}", e))?;
    
    Ok(activities)
}

#[tauri::command]
async fn delete_activity(activity_id: String) -> Result<String, String> {
    let mut activities = load_activities().await?;
    activities.retain(|a| a.id != activity_id);
    save_activities(activities).await?;
    Ok("Activity deleted successfully".to_string())
}

#[tauri::command]
async fn update_activity(activity: Activity) -> Result<String, String> {
    let mut activities = load_activities().await?;
    
    if let Some(existing) = activities.iter_mut().find(|a| a.id == activity.id) {
        *existing = activity;
    } else {
        activities.push(activity);
    }
    
    save_activities(activities).await?;
    Ok("Activity updated successfully".to_string())
}

fn main() {
    tauri::Builder::default()
        .plugin(tauri_plugin_notification::init())
        .plugin(tauri_plugin_shell::init())
        .manage(AppState {
            monitor_process: Mutex::new(None),
        })
        .invoke_handler(tauri::generate_handler![
            start_monitoring,
            stop_monitoring,
            get_app_stats,
            get_running_apps,
            get_app_config,
            set_app_classification,
            reset_all_data,
            show_distraction_alert,
            initialize_data,
            save_activities,
            load_activities,
            delete_activity,
            update_activity
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
