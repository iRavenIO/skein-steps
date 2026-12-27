# `steps`

[review.py](review.py) is `WHEN the changes in {diff:file} are reviewed without {left_out:list}`: a model reviews a change. What a review looks for is in its `SYSTEM`; change it for your project.

- A change above 200,000 characters is not shown to the model. The comment says so.
- `left_out` has the files whose changes GitLab does not show. The comment names them, so nobody takes the review for one of the whole change.

[not_reviewed.py](not_reviewed.py) is `OTHERWISE the comment says that the model refused`: the comment for a change that the model does not answer because of what it says (the reason `refusal`). After any other failure, such as a service that is down, it fails too, so the next round tries the review again.
