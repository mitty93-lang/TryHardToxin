# Anchored Host Qualification replay

Replayed the runner against a disposable extraction of Clean Host Qualification and tested the final source preview as a separate fresh extraction. An invalid manifest anchor stopped before creating an evidence directory. The legitimate manifest passed all five existing host stages with the same final integrity anchor. Regression tests cover rejection before execution, rejection of undeclared paths even with a matching manifest anchor, and use of that exact anchor in the final strict check.
