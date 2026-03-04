If you want to persist the fixes to GitHub, follow these steps.

1) If this project is already a git repository:

   Open PowerShell in the project root and run:

   ```powershell
   cd C:\laragon\www\kakumbi-agri-ai
   git add START_ADMIN.bat START_AGRITECH.bat FIXED_FILES.md .github/workflows/validate-batch.yml GIT_PUSH_INSTRUCTIONS.md
   git commit -m "Fix batch launchers: use Start-Sleep, remove unicode separators, save as ASCII; add CI validator"
   git push origin main
   ```

   - Replace `main` with your default branch name if different.
   - If push is rejected, run `git pull --rebase` then push again.

2) If this folder is not a git repo or git is not installed locally:

   - Install Git: https://git-scm.com/downloads
   - Initialize and push (if you want to create a new repo):

   ```powershell
   cd C:\laragon\www\kakumbi-agri-ai
   git init
   git add .
   git commit -m "Initial commit with batch fixes"
   # Create an empty repo on GitHub, then:
   git remote add origin https://github.com/yourusername/yourrepo.git
   git branch -M main
   git push -u origin main
   ```

3) If you cannot use git on this machine:

   - Copy the folder to another machine that has git and push from there.
   - Or compress the project and upload to GitHub via the web ("Upload files" in the repo), then open a PR.

4) Optional: Protect these files with a branch protection rule or a pre-commit/CI check:

   - The included GitHub Actions workflow `.github/workflows/validate-batch.yml` will fail PRs that contain BOM or non-ASCII bytes in the batch files.
   - Add branch protection in GitHub settings to require the workflow to pass before merging.

If you want I can attempt to run `git` here to commit and push — but I need the remote repository URL and credentials or an SSH key already configured on this machine.
