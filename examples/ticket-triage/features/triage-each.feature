FEATURE: Triage support tickets, one at a time

  RUN [Triage ticket]
    AS [triage]
  THEN {triage.results} are written to triaged.jsonl
    AS [written]

  SCENARIO OUTLINE: Triage ticket
    WHEN {ticket.text} is classified as one of bug, billing, question
      AS [label]
    RETURN {label.label}

    PER [ticket] IN {input.tickets}
