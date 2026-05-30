# Git Quick Reference Card

One-page reference for the most common Git operations.

## Daily Workflow

```bash
git status                    # What's changed?
git add .                     # Stage all changes
git add <file>               # Stage specific file
git commit -m "message"      # Commit changes
git log --oneline            # View history
git diff                     # See unstaged changes
git diff --staged            # See staged changes
```

## Branching

```bash
git branch                   # List branches
git branch <name>            # Create branch
git checkout <name>          # Switch branch
git checkout -b <name>       # Create and switch
git merge <branch>           # Merge branch
git branch -d <name>         # Delete branch
```

## Undoing Changes

```bash
git checkout -- <file>       # Discard changes (careful!)
git reset HEAD <file>        # Unstage file
git reset --soft HEAD~1      # Undo commit (keep changes)
git reset --hard HEAD~1      # Undo commit (lose changes!)
git revert <commit>          # Revert commit (new commit)
```

## Stashing

```bash
git stash                    # Save work in progress
git stash list               # List stashes
git stash apply              # Apply latest stash
git stash pop                # Apply and remove stash
git stash drop               # Delete stash
```

## GitHub Operations

```bash
git remote add origin <url>  # Add remote
git remote -v                # View remotes
git push -u origin main      # First push
git push                     # Push changes
git pull                     # Pull changes
git clone <url>              # Clone repository
```

## Viewing History

```bash
git log                      # Full history
git log --oneline            # Compact history
git log --graph --oneline    # Visual history
git show <commit>            # Show commit details
git reflog                   # All HEAD changes
```

## Useful Aliases

Add to `~/.gitconfig`:

```ini
[alias]
    st = status
    co = checkout
    br = branch
    ci = commit
    cm = commit -m
    last = log -1 HEAD
    unstage = reset HEAD --
    graph = log --graph --oneline --all
    amend = commit --amend --no-edit
```

Then use: `git st`, `git co main`, `git graph`, etc.

## Emergency Commands

```bash
# "I committed to wrong branch"
git reset --soft HEAD~1      # Undo commit
git checkout correct-branch  # Switch
git commit -m "message"      # Re-commit

# "I need my deleted file back"
git checkout HEAD -- <file>  # Restore from last commit

# "I want to see an old version"
git checkout <commit> -- <file>  # Get file from old commit

# "I messed up, start over"
git reflog                   # Find commit before mess
git reset --hard <commit>    # Go back to it
```

## Common Scenarios

### Feature Development
```bash
git checkout -b feature/new-thing
# ... make changes ...
git add .
git commit -m "Add new thing"
git checkout main
git merge feature/new-thing
git branch -d feature/new-thing
```

### Quick Fix
```bash
git checkout -b hotfix/urgent-bug
# ... fix bug ...
git add .
git commit -m "Fix urgent bug"
git checkout main
git merge hotfix/urgent-bug
```

### Experiment Safely
```bash
git checkout -b experiment/try-idea
# ... try things ...
git checkout main
git branch -D experiment/try-idea  # Delete if failed
```

## Commit Message Guidelines

```
[TYPE] Brief description (50 chars or less)

More detailed explanation if needed (wrap at 72 chars).
Explain what and why, not how.

- Bullet points are okay
- Use present tense: "Add feature" not "Added feature"

Fixes #123
```

Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`

## .gitignore Patterns

```gitignore
# Files
*.log
*.tmp
.env

# Directories
venv/
node_modules/
__pycache__/

# Keep empty directory
logs/.gitkeep
!logs/.gitkeep

# Patterns
*.py[cod]
*~
.DS_Store
```

## Configuration

```bash
# Set username and email
git config user.name "Your Name"
git config user.email "your.email@example.com"

# Use global for all repos
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# View config
git config --list
```

## Branch Naming Convention

```
feature/<name>      # New features
bugfix/<name>       # Bug fixes
hotfix/<name>       # Urgent production fixes
experiment/<name>   # Experiments
refactor/<name>     # Code refactoring
docs/<name>         # Documentation
test/<name>         # Testing improvements
```

## Key Concepts

- **Working Directory**: Your actual files
- **Staging Area**: Files ready to commit
- **Repository**: Committed history
- **HEAD**: Current branch pointer
- **origin**: Default remote name
- **main/master**: Default branch name

## Getting Help

```bash
git help <command>           # Open manual page
git <command> --help         # Same as above
git <command> -h             # Quick help
```

## Current Project Status

```
Repository: Organization Simulator
Branch: main
Commits: 3
Files: 114 tracked
Status: ✅ Ready for GitHub
```

---

**For more details, see [GIT_WORKFLOW.md](GIT_WORKFLOW.md)**
