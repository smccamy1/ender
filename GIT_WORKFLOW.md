# Git Workflow Guide

This document provides a complete guide to using Git with the Organization Simulator project.

## Initial Setup ✅

The repository has been initialized with:
- **Branch**: `main` 
- **Initial commit**: All core files committed (109 files, 36,372+ lines)
- **Comprehensive `.gitignore`**: Python, Node.js, logs, simulations, state files

## Common Git Commands

### Daily Workflow

```bash
# Check status of your changes
git status

# See what you've changed
git diff

# Stage specific files
git add <file1> <file2>

# Stage all changes
git add .

# Commit with message
git commit -m "Brief description of changes"

# View commit history
git log --oneline
git log --graph --oneline --all
```

### Viewing Changes

```bash
# Show changes in working directory
git diff

# Show changes in staged files
git diff --staged

# Show changes in specific file
git diff <filename>

# Show last commit
git show HEAD

# Show specific commit
git show <commit-hash>
```

### Branching

```bash
# Create new branch
git branch feature/new-feature

# Switch to branch
git checkout feature/new-feature

# Create and switch in one command
git checkout -b feature/new-feature

# List all branches
git branch -a

# Delete branch (after merging)
git branch -d feature/new-feature

# Force delete branch
git branch -D feature/new-feature

# Rename current branch
git branch -m new-branch-name
```

### Undoing Changes

```bash
# Discard changes in working directory (careful!)
git checkout -- <filename>

# Unstage file (keep changes)
git reset HEAD <filename>

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Undo last commit (discard changes - careful!)
git reset --hard HEAD~1

# Revert a commit (creates new commit)
git revert <commit-hash>

# View reflog (history of HEAD changes)
git reflog
```

### Stashing Changes

```bash
# Save work in progress
git stash

# Save with message
git stash save "WIP: working on security module"

# List stashes
git stash list

# Apply most recent stash
git stash apply

# Apply and remove stash
git stash pop

# Apply specific stash
git stash apply stash@{2}

# Drop stash
git stash drop stash@{0}

# Clear all stashes
git stash clear
```

## Project-Specific Workflows

### Feature Development

```bash
# 1. Create feature branch
git checkout -b feature/compliance-reporting

# 2. Make changes and commit regularly
git add simulator/modules/compliance/
git commit -m "Add compliance reporting functionality"

# 3. More commits as you work
git commit -m "Add unit tests for compliance module"
git commit -m "Update documentation"

# 4. When done, merge to main
git checkout main
git merge feature/compliance-reporting

# 5. Delete feature branch
git branch -d feature/compliance-reporting
```

### Bug Fixes

```bash
# 1. Create bugfix branch from main
git checkout -b bugfix/security-scan-timeout

# 2. Fix the bug
git add simulator/modules/security/module.py
git commit -m "Fix timeout issue in security scan"

# 3. Merge back to main
git checkout main
git merge bugfix/security-scan-timeout
```

### Experimenting Safely

```bash
# 1. Create experimental branch
git checkout -b experiment/new-algorithm

# 2. Try your changes
# ... make changes ...
git commit -m "Test new algorithm"

# 3a. If successful, merge
git checkout main
git merge experiment/new-algorithm

# 3b. If unsuccessful, delete branch
git checkout main
git branch -D experiment/new-algorithm
```

## Pre-GitHub Checklist

Before pushing to GitHub, ensure:

- [ ] All sensitive data is in `.env` (not committed)
- [ ] No hardcoded passwords or API keys
- [ ] `.gitignore` is comprehensive
- [ ] README.md is complete and accurate
- [ ] Documentation is up to date
- [ ] All tests pass
- [ ] No debug code or console.log statements

## Preparing for GitHub

### 1. Review What Will Be Pushed

```bash
# Check all tracked files
git ls-files

# Check for sensitive data
git log --all --full-history --source -- '*password*' '*secret*' '*key*'
```

### 2. Clean Commit History (Optional)

```bash
# Interactive rebase to clean up commits
git rebase -i HEAD~5  # Last 5 commits

# Options in rebase:
# pick = keep commit
# reword = change commit message
# squash = combine with previous commit
# drop = remove commit
```

### 3. Create GitHub Repository

Once you're ready to push to GitHub:

```bash
# Add remote (replace with your GitHub URL)
git remote add origin https://github.com/yourusername/organization-simulator.git

# Verify remote
git remote -v

# Push to GitHub
git push -u origin main

# Future pushes
git push
```

### 4. Recommended GitHub Settings

- **Branch Protection**: Enable for `main` branch
- **Require Pull Requests**: For collaborative work
- **Enable Issues**: Track bugs and features
- **Add Topics**: `python`, `simulation`, `docker`, `react`, `security`
- **License**: MIT (already included)

## .gitignore Patterns

Current patterns exclude:

### Runtime/Generated Files
- `simulations/*/` - Generated simulation data
- `.simulator/state/*.json` - Runtime state
- `logs/*.log` - Log files
- `dashboard/build/` - React build artifacts

### Development
- `__pycache__/` - Python bytecode
- `venv/` - Virtual environment
- `node_modules/` - Node.js dependencies
- `.pytest_cache/` - Test cache

### Sensitive
- `.env` - Environment variables
- `*.log` - Log files

### Backup Files
- `*.backup`
- `*.old`
- `*.bak`

## Best Practices

### Commit Messages

Use clear, descriptive commit messages:

```bash
# Good commits
git commit -m "Add vulnerability scanning to security module"
git commit -m "Fix CSS dark theme in SecurityView panels"
git commit -m "Optimize API performance by caching simulation state"

# Bad commits
git commit -m "fixes"
git commit -m "update"
git commit -m "stuff"
```

### Commit Frequency

- **Commit often**: After each logical change
- **Commit working code**: Don't commit broken code to main
- **One concern per commit**: Makes reverting easier

### Branch Naming

Use descriptive branch names:

```bash
feature/module-name        # New features
bugfix/issue-description   # Bug fixes
hotfix/critical-fix        # Urgent production fixes
experiment/idea-name       # Experimental work
refactor/component-name    # Code refactoring
docs/documentation-update  # Documentation changes
```

## Recovery Commands

### "I committed to the wrong branch"

```bash
# On wrong branch
git reset --soft HEAD~1

# Switch to correct branch
git checkout correct-branch

# Commit there
git commit -m "Your commit message"
```

### "I need to undo my last commit"

```bash
# Keep changes, undo commit
git reset --soft HEAD~1

# Discard changes, undo commit
git reset --hard HEAD~1
```

### "I want to go back to a previous commit"

```bash
# View commit history
git log --oneline

# Temporarily view old commit
git checkout <commit-hash>

# Create branch from old commit
git checkout -b recovery-branch <commit-hash>

# Return to latest
git checkout main
```

### "I accidentally deleted files"

```bash
# If not committed yet
git checkout HEAD -- <filename>

# If committed and want to recover
git checkout <commit-hash> -- <filename>
```

## Advanced: Interactive Rebase

Clean up commit history before pushing:

```bash
# Rebase last 5 commits
git rebase -i HEAD~5

# In editor:
# pick abc123 First commit
# squash def456 Fix typo
# reword ghi789 Add feature
# drop jkl012 Debug code

# This will:
# - Keep first commit
# - Combine second into first
# - Allow rewording third
# - Remove fourth entirely
```

## Quick Reference Card

```bash
# Essential commands
git status              # See what changed
git add <file>          # Stage file
git commit -m "msg"     # Commit with message
git log --oneline       # View history
git diff                # See changes
git checkout -b <name>  # Create branch
git merge <branch>      # Merge branch
git stash               # Save work in progress
git reset --soft HEAD~1 # Undo last commit
git reflog              # View all changes
```

## Resources

- [Official Git Documentation](https://git-scm.com/doc)
- [GitHub Guides](https://guides.github.com/)
- [Interactive Git Tutorial](https://learngitbranching.js.org/)
- [Git Cheat Sheet](https://education.github.com/git-cheat-sheet-education.pdf)

## Current Status

```
Repository: Organization Simulator
Branch: main
Initial Commit: f6fb975
Files: 109 tracked files
Lines: 36,372+ lines of code
Status: Ready for GitHub
```

---

**Next Steps**: Review this guide, practice with branches, then push to GitHub when ready!
