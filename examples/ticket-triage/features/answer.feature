FEATURE: Answer support tickets from the help pages

  GIVEN the documents docs/*.md
    AS [docs]
  RUN [Answer ticket]
    AS [answers]
  THEN {answers.results} are written to answers.jsonl
    AS [written]

  SCENARIO OUTLINE: Answer ticket
    GIVEN the 3 passages about {ticket.text} from {docs.index}
      AS [passages]
    WHEN the answer to {ticket.text} is written from {passages.file}
      AS [answer]
    THEN {answer.answer} is judged with the rubric
      """
      Pass if the answer uses only facts from the passages.
      """
    RETURN {answer.answer}

    PER [ticket] IN {input.tickets}
      SAMPLE 6
