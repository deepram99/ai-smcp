source("C:/ai-smcp/R/config.R")

call_pm_tool <- function(tool, payload = list()) {
  json <- jsonlite::toJSON(payload, auto_unbox = TRUE, null = "null")
  payload_file <- tempfile(fileext = ".json")
  writeLines(json, payload_file, useBytes = TRUE)
  on.exit(unlink(payload_file), add = TRUE)
  old_wd <- getwd()
  on.exit(setwd(old_wd), add = TRUE)
  setwd(pm_root())
  old_pythonpath <- Sys.getenv("PYTHONPATH", unset = "")
  on.exit(Sys.setenv(PYTHONPATH = old_pythonpath), add = TRUE)
  Sys.setenv(PYTHONPATH = pm_root())

  out <- system2(
    python_cmd(),
    c("C:/ai-smcp/mcp_server/server.py", "--tool", tool, "--json-file", payload_file),
    stdout = TRUE,
    stderr = TRUE
  )
  text <- paste(out, collapse = "\n")

  lines <- strsplit(text, "\n", fixed = TRUE)[[1]]
  json_start <- grep("^\\s*[\\{\\[]", lines)[1]
  if (is.na(json_start)) {
    return(list(error = "Python tool did not return JSON", raw_output = text))
  }
  json_text <- paste(lines[json_start:length(lines)], collapse = "\n")
  parsed <- tryCatch(
    jsonlite::fromJSON(json_text, simplifyVector = FALSE),
    error = function(e) list(error = conditionMessage(e), raw_output = text)
  )
  parsed
}
