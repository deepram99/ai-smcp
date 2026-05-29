ask_pm_tower <- function(question, project_id = "P200", access_role = "steering_committee") {
  call_pm_tool("ask_pm_tower", list(question = question, selected_project_id = project_id, access_role = access_role, data_mode = "smoke", benchmark_mode = TRUE))
}

