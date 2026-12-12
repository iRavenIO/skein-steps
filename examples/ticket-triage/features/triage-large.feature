FEATURE: Triage a large ticket file

  RUN [Triage part]
    AS [triage]
  THEN the files {triage.results} are joined into triaged.jsonl
    AS [joined]

  SCENARIO OUTLINE: Triage part
    WHEN each row of the part {part} is classified by text as one of bug, billing, question
      AS [classified]
    RETURN {classified.output}

    PER [part] IN {input.tickets}
      IN BATCHES OF 500
