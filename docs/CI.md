# CI with GitHub Actions

CI (continuous integration) means automated checks that run whenever code changes. GitHub Actions is the service that runs them here.

## What this repo runs

The workflow is [.github/workflows/tests.yml](../.github/workflows/tests.yml).

| Item | Value |
|---|---|
| Runs on | every pull request, and every push to `main` (a merge is a push) |
| Machine | `ubuntu-latest` |
| Checks | the Python in `src`, `control` and `tests` compiles, then the unit tests run |

It does not test the SQL or the Spark loads, connect to Databricks, deploy or run any jobs.

## Add CI to another repo

1. Create a branch.
2. Add `.github/workflows/tests.yml`. Copy the file from this repo as a start.
3. Set `on:` to say when it runs.
4. Set `runs-on:` to say what machine it runs on.
5. Under `steps:`, check out the code, install the language, then run your commands. Change the Python version and the `run:` lines to fit.
6. Commit, push and open a pull request.

GitHub picks up the file from the branch, and the result shows on the pull request and on the **Actions** tab. Actions is on by default for most repos. It can be turned off under **Settings > Actions**.

## Read a result

| Icon | Meaning |
|---|---|
| Green check | Passed |
| Red X | Failed or cancelled |
| Yellow dot | Queued or running |

For a failure, open the run, select the job and expand the failed step. Run the same command locally, fix it and push again. The workflow reruns on its own.

A run that stays queued usually has no runner yet. Check https://www.githubstatus.com before changing the workflow.

## Run the same checks locally

```
python -m compileall -q src control tests
python -m unittest discover tests
```
