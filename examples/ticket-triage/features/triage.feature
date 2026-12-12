FEATURE: Triage support tickets

  WHEN the rows of data/tickets.csv are counted
    AS [count]
  AND each row of data/tickets.csv is classified by text as one of bug, billing, question into triaged.jsonl
    AS [triage]
  THEN {triage.output} is compared with data/labels.csv by id
    AS [score]
  AND {triage.counts} is judged with the rubric
    """
    Pass if no single label has more than two thirds of the tickets.
    """
    AS [verdict]
