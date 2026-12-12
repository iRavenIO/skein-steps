FEATURE: Triage the first six support tickets

  WHEN the rows of data/tickets-small.csv are counted
    AS [count]
  AND each row of data/tickets-small.csv is classified by text as one of bug, billing, question into triaged-small.jsonl
    AS [triage]
  THEN {triage.output} is compared with data/labels-small.csv by id
    AS [score]
  AND {triage.counts} is judged with the rubric
    """
    Pass if the counts look like a plausible mix of tickets.
    """
    AS [verdict]
