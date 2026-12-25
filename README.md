# Semgrep and Trivy CI/CD lab

A 45-minute DevSecOps exercise for pairs. Start with a passing Python unit test and two failing security checks. Fix both findings, record the retest, and merge to produce a downloadable release candidate.

| Check | What it looks at | Starter | After the fixes |
| --- | --- | --- | --- |
| Unit tests | Behavior of the Python app | Pass, exit 0 | Pass, exit 0 |
| Semgrep SAST | Synthetic hardcoded password in `app.py` | Finding `lab-hardcoded-demo-password`, exit 1 | Pass, exit 0 |
| Trivy Dockerfile | Container runs as root | Finding `DS-0002`, exit 5 | Pass, exit 0 |
| Package release candidate | Delivery artifact on a push to `main` | Skipped | Published after merge |

## 1. Run the baseline · 10 minutes

### GitHub Actions

Use an empty disposable classroom repository with Actions enabled. Extract the ZIP and open a terminal in the folder containing `app.py`. Keep the hidden `.github` folder when copying the files. Run the following after replacing the URL with your classroom repository's clone URL.

```text
git init -b main
git add .
git commit -m "Add DevSecOps lab starter"
git remote add origin YOUR_CLASSROOM_REPO_URL
git push -u origin main
```

Open the repo's **Actions → DevSecOps lab** and select the run. The jobs run independently so both scanners can report findings. Download **semgrep-report** and **trivy-report** from the run's **Artifacts** section. Record the run URL, finding IDs, and affected lines.

### Windows PowerShell

For a local run, use 64-bit Python 3.12 and Trivy `0.76.1` on PATH. Download Trivy from the [official v0.76.1 release](https://github.com/aquasecurity/trivy/releases/tag/v0.76.1) or install the matching package with Winget where available. The first Semgrep install needs PyPI access. Run from the extracted folder.

```powershell
trivy --version
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-ci.txt
.\.venv\Scripts\python.exe ci/lab.py all
$LASTEXITCODE
```

Use `python -m venv .venv` if your 3.12 installation provides `python` instead of `py`. On Linux, use `python3.12 -m venv .venv` and replace `.\.venv\Scripts\python.exe` with `.venv/bin/python`.

The combined runner returns 1 when any check fails and prints the individual exit codes. Read reports in `reports/semgrep.json` and `reports/trivy.json`. Keep copies of both baseline reports before you rerun because the next scan replaces them.

```powershell
(Get-Content reports/semgrep.json -Raw | ConvertFrom-Json).results |
    Select-Object check_id, path, start
(Get-Content reports/trivy.json -Raw | ConvertFrom-Json).Results.Misconfigurations |
    Select-Object ID, Severity, @{Name='Line'; Expression={$_.CauseMetadata.StartLine}}, Title
```

## 2. Fix both findings · 15 minutes

For the GitHub route, start with `git switch -c fix/security-findings`. Make the same edits for the local route.

1. In `app.py`, read `DEMO_PASSWORD` from the environment. Raise a clear error if it is missing or empty. Keep the `health()` behavior the same. The starter value is a classroom placeholder and the app never uses it for authentication.
2. Extend `test_app.py` to exercise a missing setting and a supplied synthetic value. Use `unittest.mock.patch.dict` to scope environment changes to each test.
3. In `Dockerfile`, switch the final `USER` to a non-root numeric user and group such as `10001:10001`. The app only needs read access to its copied source.
4. Rerun the same checks. Keep the scanner rule and severity threshold intact so the before and after results are comparable.

## 3. Retest and deliver · 10 minutes

For GitHub, commit the source, test, and Dockerfile changes. Push the branch and open a pull request into `main`.

```text
git add app.py test_app.py Dockerfile
git commit -m "Load demo setting at runtime and use non-root container user"
git push -u origin fix/security-findings
```

In **Checks**, verify that **Unit tests**, **Semgrep SAST**, and **Trivy Dockerfile** all pass. If authorized to merge, merge the PR and open the new Actions run on `main`. Download the `release-candidate-<commit SHA>` workflow artifact. It contains `release-candidate.zip` with the app and Dockerfile. Unpack the inner ZIP and run `python app.py` to see `ok`.

For the local route, rerun `ci/lab.py all`. When the combined exit code is 0, run `ci/lab.py package` with the same Python executable to create `dist/release-candidate.zip`.

The lab's delivery step publishes a build input bundle as a CI artifact. The Dockerfile checks use the bundled Trivy policies and require neither a Docker daemon nor a CVE database. The Trivy log can show “Falling back to embedded checks” on a fresh run. Use the exit code and JSON report to read the verdict.

## 4. Submit your handoff · 10 minutes

Send a short note with the baseline run link or local evidence, each finding ID and location, the changes made, and the retest run link or local evidence. Include the release artifact name if you published it. Explain in one sentence why the original health test could pass alongside both findings.

## Jenkins alternative

Use a disposable **Multibranch Pipeline** pointing to this repo. The Linux agent labeled `linux-python-lab` needs Python 3.12 with venv support, Git, Trivy `0.76.1` on PATH, and PyPI access. Configure the job to build trusted classroom branches and let Jenkins discover the root `Jenkinsfile`. Read check verdicts in the stage view and download reports from **Artifacts**. A passing `main` build also archives the release candidate. [Jenkinsfile reference](https://www.jenkins.io/doc/book/pipeline/jenkinsfile/)

## Optional image scan · 10 minutes

On a prepared machine with Docker running, build the fixed app and scan the resulting image. Trivy needs network access for the vulnerability database on its first image scan. The report depends on the base image and the database at scan time.

```text
docker build -t devsecops-lab:fixed .
docker run --rm devsecops-lab:fixed
docker image inspect --format "{{.Config.User}}" devsecops-lab:fixed
trivy image --scanners vuln --severity HIGH,CRITICAL --format table devsecops-lab:fixed
```

Compare the image scan's package names and CVE IDs with the Dockerfile scan's configuration finding. [Trivy image scanning](https://trivy.dev/docs/latest/guide/target/container_image/)

## References

- [Semgrep Community Edition in CI](https://docs.semgrep.dev/deployment/oss-deployment)
- [Trivy configuration scan options](https://trivy.dev/docs/latest/guide/references/configuration/cli/trivy_config/)
- [GitHub Actions workflow artifacts](https://docs.github.com/en/actions/tutorials/store-and-share-data)
