## A worked example: a large file

Classifying 20 000 tickets in one step works, because the step streams: it reads one row, asks the model, writes one row, and never holds the file. But a failure at row 19 000 starts the step again, and every row costs a model call. For a file this size, split the work into passes with the core's outline, so that a run that stops can be continued and the finished parts are kept:

```skein
FLOW: Triage a large ticket file

  RUN the triage of every part [Triage part]
    AS [triage]
  THEN the files {triage.results} are joined into triaged.jsonl

  SCENARIO OUTLINE: Triage part
    WHEN each row of the part {part} is classified by text as one of bug, billing, question
      AS [classified]
    RETURN {classified.output}

    PER [part] IN {input.tickets}
      IN BATCHES OF 500
```

```console
skein run flows/triage-large.skein --input tickets=data/big.csv
skein resume <run-id>          # after a stop: the finished passes are not run again
```

`PER … IN BATCHES OF 500` makes passes of 500 rows; the core indexes the file in a job of its own and each pass reads only its rows. `classify_slice` is `classify_rows` for one such part (the same loop, the same retries of a row), and `join_files` puts the parts back in order. The whole example, with a test over 20 000 rows, is [examples/ticket-triage](../examples/ticket-triage/README.md).
