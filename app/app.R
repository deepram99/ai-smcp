source("C:/ai-smcp/app/global.R")

ui <- fluidPage(
  titlePanel("AI-SMCP PM Tower"),
  tabsetPanel(
    tabPanel("Executive Overview", verbatimTextOutput("overview")),
    tabPanel("Synthetic Data Generator",
      selectInput("mode", "Mode", c("smoke", "scenario", "stress")),
      numericInput("scale", "Scale factor", 1, min = 0.1, max = 10, step = 0.1),
      actionButton("generate", "Generate"),
      verbatimTextOutput("generate_out")
    ),
    tabPanel("Ingestion",
      selectInput("available_batch", "Available inbox batches", choices = c("Manual entry" = "")),
      actionButton("refresh_batches", "Refresh inbox list"),
      textInput("batch_path", "Batch path", "C:/ai-smcp/data/inbox/batch_001"),
      verbatimTextOutput("sample_batch_help"),
      verbatimTextOutput("batch_manifest_hint"),
      actionButton("ingest", "Submit ingestion batch"),
      verbatimTextOutput("ingest_out")
    ),
    tabPanel("Indexes",
      actionButton("build_indexes", "Build / rebuild indexes"),
      verbatimTextOutput("index_out")
    ),
    tabPanel("PM Copilot",
      textAreaInput("question", "Question", "Why is P200 red, what changed since last week, and what decisions are needed this week?", width = "100%", height = "90px"),
      selectInput("project_id", "Project", c("P200", "P100", "P300", "P400", "P500")),
      selectInput("lens", "Lens", c("Executive Lens", "Delivery Risk Lens", "Financial Exposure Lens", "Dependency Lens", "Audit Evidence Lens")),
      selectInput("access_role", "Access role", c("public", "internal", "pm_leadership", "steering_committee", "restricted"), selected = "steering_committee"),
      actionButton("ask", "Ask"),
      h4("Answer"), verbatimTextOutput("answer"),
      h4("Generation"), verbatimTextOutput("generation"),
      h4("Evidence ledger"), tableOutput("ledger"),
      h4("Diagnostics"), verbatimTextOutput("ask_diag"),
      h4("Verification"), verbatimTextOutput("verification")
    ),
    tabPanel("Evidence Explorer", verbatimTextOutput("evidence")),
    tabPanel("Dependency Graph", verbatimTextOutput("graph")),
    tabPanel("Benchmarks",
      actionButton("benchmark", "Run smoke benchmark"),
      verbatimTextOutput("benchmark_out")
    ),
    tabPanel("Diagnostics",
      actionButton("diagnostics", "Refresh diagnostics"),
      verbatimTextOutput("diagnostics_out")
    )
  )
)

server <- function(input, output, session) {
  inbox_root <- "C:/ai-smcp/data/inbox"

  list_inbox_batches <- function() {
    if (!dir.exists(inbox_root)) {
      return(character())
    }
    batch_dirs <- list.dirs(inbox_root, recursive = FALSE, full.names = TRUE)
    batch_dirs[file.exists(file.path(batch_dirs, "manifest.jsonl"))]
  }

  ledger_to_table <- function(ledger) {
    if (length(ledger) == 0) {
      return(data.frame())
    }
    keep <- c(
      "evidence_item_id", "source_type", "source_id", "project_id",
      "artifact_type", "evidence_strength", "recency", "retrieval_sources",
      "rrf_score", "rerank_score", "graph_path", "citation_label",
      "evidence_text"
    )
    rows <- lapply(ledger, function(item) {
      normalized <- setNames(as.list(rep("", length(keep))), keep)
      for (name in intersect(keep, names(item))) {
        normalized[[name]] <- item[[name]]
      }
      normalized <- lapply(normalized, function(value) {
        if (is.null(value) || length(value) == 0) {
          ""
        } else if (length(value) > 1) {
          paste(unlist(value), collapse = ", ")
        } else {
          as.character(value)
        }
      })
      as.data.frame(normalized, stringsAsFactors = FALSE)
    })
    table <- do.call(rbind, rows)
    table[, keep, drop = FALSE]
  }

  refresh_batch_choices <- function(selected_path = "") {
    batches <- list_inbox_batches()
    labels <- setNames(batches, basename(batches))
    updateSelectInput(
      session,
      "available_batch",
      choices = c("Manual entry" = "", labels),
      selected = if (selected_path %in% batches) selected_path else ""
    )
  }

  refresh_batch_choices()

  observeEvent(input$refresh_batches, {
    refresh_batch_choices(input$batch_path)
  })

  observeEvent(input$available_batch, {
    if (nzchar(input$available_batch)) {
      updateTextInput(session, "batch_path", value = input$available_batch)
    }
  })

  output$batch_manifest_hint <- renderText({
    if (!nzchar(input$batch_path)) {
      return("Select a batch from the inbox list or paste a full batch path. The batch folder must contain manifest.jsonl and files/.")
    }
    manifest <- file.path(input$batch_path, "manifest.jsonl")
    if (file.exists(manifest)) {
      paste("manifest:", manifest)
    } else {
      paste("manifest not found at:", manifest)
    }
  })

  output$sample_batch_help <- renderText({
    paste(
      "Sample batch paths:",
      "C:/ai-smcp/data/inbox/batch_smoke",
      "C:/ai-smcp/data/inbox/batch_real_smoke",
      "C:/ai-smcp/data/inbox/batch_pptx_html",
      sep = "\n"
    )
  })

  output$overview <- renderText("Local-first PM Tower smoke path. Generate data, build indexes, ask P200 questions, and run benchmarks.")
  observeEvent(input$generate, {
    output$generate_out <- renderPrint(call_pm_tool("generate_synthetic_pm_universe", list(mode = input$mode, scale_factor = input$scale)))
  })
  observeEvent(input$ingest, {
    output$ingest_out <- renderText("Submitting ingestion batch...")
    output$ingest_out <- renderPrint(call_pm_tool("submit_ingestion_batch", list(batch_path = input$batch_path)))
  })
  observeEvent(input$build_indexes, {
    output$index_out <- renderPrint(call_pm_tool("rebuild_faiss_index", list(mode = "smoke")))
  })
  response <- eventReactive(input$ask, {
    ask_pm_tower(input$question, input$project_id, input$access_role)
  })
  output$answer <- renderText(response()$answer)
  output$generation <- renderPrint(list(generator = response()$generator, performance = response()$performance))
  output$ledger <- renderTable(ledger_to_table(response()$evidence_ledger), striped = TRUE, bordered = TRUE)
  output$ask_diag <- renderPrint(response()$retrieval_diagnostics)
  output$verification <- renderPrint(response()$verification)
  output$evidence <- renderPrint(call_pm_tool("retrieve_pm_evidence", list(question = "P200 red blockers", mode = "smoke", role = "steering_committee"))$reranked)
  output$graph <- renderPrint(call_pm_tool("expand_pm_graph", list(seed_nodes = list("P200"), mode = "smoke", access_role = "steering_committee", hops = 2)))
  observeEvent(input$benchmark, {
    output$benchmark_out <- renderPrint(call_pm_tool("run_benchmark_suite", list(mode = "smoke")))
  })
  observeEvent(input$diagnostics, {
    output$diagnostics_out <- renderPrint(call_pm_tool("get_diagnostics", list(mode = "smoke")))
  })
}

shinyApp(ui, server)
