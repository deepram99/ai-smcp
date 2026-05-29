build_context_packet <- function(question, project_id = "P200", lens = "Executive Lens", access_role = "steering_committee") {
  list(question = question, selected_project_id = project_id, selected_lens = lens, access_role = access_role)
}

