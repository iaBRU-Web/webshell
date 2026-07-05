# 🚀 Bruos WebShell - Deployment Guide

## Quick Deploy to Vercel (Recommended)

### Option 1: One-Click from CLI

```bash
# Login to Vercel
vercel login

# Deploy to production
vercel --prod

# Or deploy to staging first
vercel
```

### Option 2: From Git Repository

1. **Connect your GitHub/GitLab account** to Vercel
2. **Import the project**:
   - Go to https://vercel.com/new
   - Select your Git repository
   - Click "Import"

3. **Vercel automatically detects**:
   - Python backend (via `vercel.json`)
   - Framework: Flask
   - Build: Uses `requirements.txt`

4. **No configuration needed** - Click Deploy!

### Option 3: Web UI Direct Upload

1. Visit https://vercel.com/new
2. Click "Clone Template" → Paste your Git URL
3. Configure project name
4. Click "Deploy"

---

## Deployment Checklist

- ✅ **Backend**: Flask in `/api/index.py`
- ✅ **Routes**: Configured in `vercel.json`
- ✅ **Dependencies**: Listed in `requirements.txt`
- ✅ **Frontend**: Embedded HTML in Flask route
- ✅ **Environment**: No env vars required
- ✅ **CORS**: Handled by Flask
- ✅ **Performance**: Optimized for Vercel Functions

---

## Environment Variables

**No environment variables required!** The application works out of the box.

Optional (if you want to customize):
- None currently used

---

## Post-Deployment

### 1. Verify Deployment
```bash
# Get your deployment URL
vercel --prod

# Test the API
curl https://your-project.vercel.app
```

### 2. Custom Domain (Optional)
```bash
# Add custom domain
vercel domains add your-domain.com

# Update DNS records as instructed
```

### 3. Monitor Performance
- Visit https://vercel.com/dashboard
- Check analytics and logs
- Monitor function execution time

---

## Local Development

### Setup
```bash
# Clone repository
git clone <your-repo>
cd bruos-webshell

# Create virtual environment
uv venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
uv pip install -r requirements.txt
```

### Run Locally
```bash
# Development server
python -m flask --app api.index run --port 3000

# Production simulation
gunicorn api.index:app --bind 0.0.0.0:3000
```

### Test Commands
```bash
# Test the API
curl -X POST http://localhost:3000/api/index \
  -H "Content-Type: application/json" \
  -d '{"command": "help"}'

# Test multiple commands
curl -X POST http://localhost:3000/api/index \
  -H "Content-Type: application/json" \
  -d '{"command": "whoami && hostname"}'
```

---

## File Structure for Deployment

```
bruos-webshell/
├── api/
│   ├── __init__.py          # Empty file for Python package
│   └── index.py             # Flask app (Vercel uses this)
├── vercel.json              # Build & route config
├── requirements.txt         # Python dependencies
├── package.json             # Node metadata
├── README.md                # Documentation
├── .gitignore               # Git ignore rules
├── .vercelignore            # Vercel ignore rules
└── DEPLOYMENT.md            # This file
```

---

## Troubleshooting Deployment

### Issue: "No matching build found"
**Solution**: Make sure `vercel.json` exists with correct Python build config

### Issue: "Module not found"
**Solution**: Add missing dependencies to `requirements.txt`:
```bash
pip freeze > requirements.txt
```

### Issue: "Function cold start too slow"
**Solution**: This is normal. Vercel Functions warm up on subsequent requests.

### Issue: "Commands timing out"
**Solution**: Increase timeout in `vercel.json`:
```json
{
  "functions": {
    "api/index.py": {
      "maxDuration": 30
    }
  }
}
```

### Issue: "Port already in use (local)"
**Solution**:
```bash
# Kill process on port 3000
lsof -i :3000
kill -9 <PID>

# Or use different port
python -m flask --app api.index run --port 5000
```

---

## Configuration Files Explained

### `vercel.json`
```json
{
  "version": 2,
  "builds": [
    {
      "src": "api/index.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/",
      "dest": "/api/index.py"
    },
    {
      "src": "/api/index",
      "dest": "/api/index.py"
    }
  ]
}
```

Routes `/` and `/api/index` both to the Flask app

### `requirements.txt`
```
flask==3.0.3            # Web framework
python-dotenv==1.0.0    # Environment variables
gunicorn==21.2.0        # Production server
```

### `package.json`
```json
{
  "name": "bruos-webshell",
  "version": "2.0.0",
  "scripts": {
    "dev": "python -m flask --app api.index run",
    "build": "echo 'Python project - no build needed'",
    "start": "gunicorn api.index:app"
  }
}
```

---

## Performance Metrics

Expected performance on Vercel:

| Metric | Value |
|--------|-------|
| Cold Start | 1-3s |
| Warm Start | 50-100ms |
| Command Execution | 10-100ms |
| Page Load | < 500ms |
| Memory Usage | ~50MB |
| Request Timeout | 60s default |

---

## Monitoring & Analytics

### View Logs
```bash
vercel logs <function-name>
```

### Monitor from Dashboard
1. Go to https://vercel.com/dashboard
2. Select your project
3. Check "Deployments" tab
4. Click on a deployment to see logs

### Set Up Alerts
- Email notifications for deployment failures
- Slack integration for real-time alerts
- Custom webhooks for CI/CD

---

## Security Considerations

✅ **Safe to Deploy**:
- No hardcoded secrets
- Network tools are simulated (no actual execution)
- File operations are sandboxed
- Commands run with timeouts

⚠️ **Best Practices**:
1. Don't expose sensitive system information
2. Limit access with authentication if needed
3. Monitor logs for suspicious activity
4. Use HTTPS (automatic on Vercel)
5. Set up DDoS protection

---

## Scaling & Limits

- **Concurrent Functions**: Unlimited
- **Function Duration**: 60 seconds default
- **Memory**: 3GB available
- **Storage**: Temporary `/tmp` only
- **Executions**: Billed by execution time

---

## CI/CD Integration

### GitHub Actions Example
```yaml
name: Deploy to Vercel
on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to Vercel
        run: vercel --prod
        env:
          VERCEL_TOKEN: ${{ secrets.VERCEL_TOKEN }}
```

---

## Rollback

If deployment has issues:

```bash
# List recent deployments
vercel list

# Rollback to previous deployment
vercel alias <project-name> <deployment-url>

# Or use Vercel dashboard
# Projects → Select Project → Deployments → Right-click → Promote to Production
```

---

## Update & Maintenance

### Update Dependencies
```bash
# Check for updates
pip list --outdated

# Update in requirements.txt manually, then:
pip install -r requirements.txt
git add requirements.txt
git commit -m "update: upgrade dependencies"
vercel --prod
```

### Push Updates
```bash
git add .
git commit -m "feat: description of changes"
git push
# Vercel auto-deploys on push to main branch
```

---

## Cost

**Bruos WebShell** is free to deploy on Vercel's hobby plan!

- Free tier includes:
  - 100 deployments/month
  - Function executions included
  - Bandwidth: 100 GB/month
  - No credit card required

---

## Support & Resources

- **Vercel Docs**: https://vercel.com/docs
- **Flask Docs**: https://flask.palletsprojects.com
- **Python Docs**: https://docs.python.org/3/
- **GitHub Issues**: Report bugs in your repo

---

**Ready to Deploy?**

```bash
vercel --prod
```

Your Bruos WebShell will be live in seconds! 🎉

---

Made with ❤️ by Bruos Team  
Version 2.0 | Production Ready | Vercel Optimized
