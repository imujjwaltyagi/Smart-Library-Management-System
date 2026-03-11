# 🔗 Add Google Login to Library Management System

## 🚀 Quick Setup Guide

### Step 1: Get Google OAuth Credentials

1. **Go to Google Cloud Console**
   - Visit: https://console.cloud.google.com/
   - Sign in with your Google account

2. **Create a New Project**
   - Click "Select a project" at the top
   - Click "New Project"
   - Name it "Library Management System"
   - Click "Create"

3. **Enable Google People API**
   - Go to "APIs & Services" > "Library"
   - Search for "Google People API"
   - Click on it and click "Enable"

4. **Create OAuth 2.0 Credentials**
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth 2.0 Client ID"
   - Choose "Web application" as the application type
   - **Set authorized redirect URI to**: `http://localhost:8080/callback`
   - Click "Create"

5. **Copy Your Credentials**
   - Copy the "Client ID" (looks like: `123456789-abcdefg.apps.googleusercontent.com`)
   - Copy the "Client Secret" (looks like: `GOCSPX-abcdefghijklmnopqrstuvwxyz`)

### Step 2: Configure the Application

1. **Edit the Configuration File**
   - Open `google_oauth_config.json`
   - Replace `YOUR_GOOGLE_CLIENT_ID` with your actual Client ID
   - Replace `YOUR_GOOGLE_CLIENT_SECRET` with your actual Client Secret
   - Change `"setup_complete": false` to `"setup_complete": true`

2. **Test the Configuration**
   ```bash
   python3 test_google_config.py
   ```

3. **Start the Application**
   ```bash
   python3 run_gui.py
   ```

### Step 3: Use Google Login

1. **Click "Sign in with Google"** button (will appear after configuration)
2. **Complete authentication** in your browser
3. **You'll be automatically logged in!**

## 🎯 Features You'll Get

- ✅ **One-click Google login**
- ✅ **Automatic account creation** for new users
- ✅ **Secure OAuth 2.0 authentication**
- ✅ **Seamless user experience**
- ✅ **No password management needed**

## 🔧 Troubleshooting

### If "Google OAuth not configured" appears:
- Check that you've replaced the placeholder values
- Verify your Client ID ends with `.apps.googleusercontent.com`
- Make sure `setup_complete` is set to `true`

### If authentication fails:
- Check your Google Cloud Console settings
- Verify the redirect URI is exactly: `http://localhost:8080/callback`
- Ensure Google People API is enabled

### If you get import errors:
- Install dependencies: `pip install -r requirements.txt`
- Check that all packages are installed correctly

## 🎉 Success!

Once configured, users can:
- Sign in with their Google accounts
- Have accounts automatically created
- Enjoy seamless authentication
- Use all library features immediately

**Your library system will have modern Google authentication! 🚀**
