# GitHub Integration Guide

## Creating Your GitHub Repository

### Step 1: Create Repository on GitHub

1. Go to https://github.com/new
2. Enter repository name: `image-to-excel-word`
3. Description: "Transform images into editable Excel/Word files with AI-powered OCR"
4. Choose visibility:
   - **Public** - Anyone can see and fork
   - **Private** - Only you can access
5. Do NOT initialize with README (we already have one)
6. Click "Create repository"

### Step 2: Configure Local Git Repository

```bash
# Navigate to project
cd image-to-excel-word

# Initialize git (if not already done)
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Image to Excel/Word Converter v1.0.0"

# Add remote repository
git remote add origin https://github.com/YOUR_USERNAME/image-to-excel-word.git

# Rename branch to main (if needed)
git branch -M main

# Push to GitHub
git push -u origin main
```

### Step 3: Verify on GitHub

1. Visit: `https://github.com/YOUR_USERNAME/image-to-excel-word`
2. Verify all files are visible
3. Check that README.md renders properly

---

## Repository Setup

### Add Repository Topics

On GitHub repository page:
- Click "About" (gear icon)
- Add topics: `ocr`, `pdf`, `excel`, `python`, `fastapi`, `react`, `image-processing`

### Add Repository Description

- **Description**: "AI-powered OCR for converting images to Excel/Word documents"
- **Website**: (optional) Your deployment URL
- **Topics**: As listed above

---

## Branches & Workflow

### Main Branches

```bash
# main - Production-ready code
git checkout main

# develop - Development branch
git checkout -b develop
git push -u origin develop
```

### Feature Branches

```bash
# Create feature branch
git checkout -b feature/user-authentication

# Work on feature
git add .
git commit -m "Add user authentication"

# Push to GitHub
git push origin feature/user-authentication

# Create Pull Request on GitHub
# - Go to repository
# - Click "Pull requests"
# - Click "New pull request"
# - Select main and your feature branch
# - Add description
# - Click "Create pull request"
```

---

## Collaboration

### Adding Collaborators

1. Go to repository Settings
2. Click "Collaborators" (left menu)
3. Click "Add people"
4. Enter GitHub username and set permissions

### Protection Rules

1. Settings → Branches
2. Click "Add rule"
3. Pattern: `main`
4. Enable:
   - Require pull request reviews
   - Require status checks to pass
   - Require branches to be up to date

---

## CI/CD Status

GitHub Actions automatically runs tests on push:

1. Go to "Actions" tab in repository
2. View workflow runs
3. Click run to see details

**Workflow**: `.github/workflows/tests.yml`
- ✅ Backend tests with pytest
- ✅ Frontend build verification
- ✅ ESLint linting

---

## Releases & Versioning

### Create a Release

```bash
# Tag version
git tag -a v1.0.0 -m "Release version 1.0.0"

# Push tag
git push origin v1.0.0
```

### On GitHub

1. Go to "Releases" tab
2. Click "Create a new release"
3. Tag: `v1.0.0`
4. Title: `Release v1.0.0`
5. Description: (copy from CHANGELOG.md)
6. Attach files if needed
7. Click "Publish release"

---

## Issues & Project Management

### Creating Issues

1. Click "Issues" tab
2. Click "New issue"
3. Use templates for:
   - Bug reports
   - Feature requests
   - Documentation

### Project Board

1. Click "Projects" tab
2. Click "New project"
3. Choose template: "Automated kanban"
4. Add issues to board
5. Move cards as work progresses

---

## Documentation

### README Setup

Your README.md is auto-displayed on repository home page:
- Features clearly listed
- Installation instructions
- Quick start guide
- API documentation link
- Deployment guide link

### GitHub Pages (Optional)

To host documentation:

1. Settings → Pages
2. Source: `main` branch, `/docs` folder
3. Choose theme (if desired)
4. Site will be available at: `https://YOUR_USERNAME.github.io/image-to-excel-word`

---

## Security & Secrets

### Protecting Sensitive Data

Never commit:
- `.env` files (added to .gitignore)
- API keys
- Private keys (`.pem`, `.key`)
- Database credentials

### GitHub Secrets

For GitHub Actions to access secrets:

1. Settings → Secrets and variables → Actions
2. Click "New repository secret"
3. Name: `SECRET_KEY`, Value: (your secret)
4. Use in workflow: `${{ secrets.SECRET_KEY }}`

---

## Contributing Guidelines

Share with contributors:

1. Fork the repository
2. Create feature branch
3. Follow code style (README → Contributing)
4. Add tests
5. Create Pull Request
6. Respond to review feedback

See: `docs/CONTRIBUTING.md`

---

## Badges

Add to README.md:

```markdown
![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)
![React](https://img.shields.io/badge/React-18-blue?logo=react)
![License](https://img.shields.io/badge/License-MIT-green)
```

---

## Monitoring

### Traffic

1. Click "Insights" tab
2. View traffic graphs
3. Monitor clones and visitors

### Stars & Forks

- Watch for trending
- Create releases for new features
- Engage with community

---

## Deployment Integration

### Connect to Deployment Service

**Heroku** (Deprecated - use alternatives):
- Railway: https://railway.app
- Render: https://render.com
- Vercel: https://vercel.com

**AWS, Google Cloud, Azure**:
- See `docs/DEPLOYMENT.md` for setup

---

## Community

### Share Your Project

- Post on:
  - Reddit (r/Python, r/webdev)
  - Dev.to
  - Twitter/X with #Python #React
  - Product Hunt
  - Hacker News

### Get Help

- GitHub Discussions (enable in settings)
- Create issue for bugs
- Detailed documentation for FAQs

---

## Maintenance

### Keep Updated

```bash
# Fetch latest
git fetch origin

# View remote branches
git branch -r

# Pull latest changes
git pull origin main
```

### Regular Tasks

- [ ] Review and merge pull requests
- [ ] Respond to issues
- [ ] Update dependencies
- [ ] Release new versions
- [ ] Update documentation

---

## Troubleshooting

### Authentication Issues

```bash
# Use personal access token
# Settings → Developer settings → Personal access tokens → Tokens (classic)
# Generate new token with repo scope
# Use as password when pushing

git remote set-url origin https://YOUR_TOKEN@github.com/YOUR_USERNAME/image-to-excel-word.git
```

### Large Files

```bash
# Remove from git history
git rm --cached large-file.zip
git commit -m "Remove large file"

# Use Git LFS for large files
git lfs install
git lfs track "*.zip"
```

---

## Resources

- [GitHub Documentation](https://docs.github.com)
- [Git Official Guide](https://git-scm.com/doc)
- [GitHub Flavored Markdown](https://github.github.com/gfm/)
- [gitignore.io](https://gitignore.io) - Generate .gitignore files

---

## Next Steps

1. ✅ Create repository
2. ✅ Push code
3. ✅ Add topics & description
4. ✅ Enable GitHub Pages (optional)
5. ✅ Set up branch protection
6. ✅ Invite collaborators (if team)
7. ✅ Create project board
8. ✅ Share with community

---

**Your project is ready for GitHub!** 🚀

Questions? Check [README.md](../README.md) or create an issue.
