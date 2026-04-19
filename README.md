# Garden Commons Application

A Flask-based community garden management system designed for local deployment.

## Getting Started

### Local Development (Mac)

To run the application locally on your Mac:

1. Open your terminal and navigate to the project directory:
   ```bash
   cd /Users/fossilcreek/Documents/local_dev/community-garden-hotspot
   ```
2. Run the setup script to install dependencies (only needed the first time):
   ```bash
   ./setup.sh
   ```
3. Start the application:
   ```bash
   ./run.sh
   ```
4. Access the app in your browser at: `http://localhost:5001` or `http://127.0.0.1:5001`

*(Note: The app is configured to run on Port `5001` to avoid conflicting with the macOS AirPlay Receiver which runs on Port `5000`)*

### Remote Deployment (woodhaven.local)

To update the code on your deployment device (`doug@woodhaven.local`):

1. **Deploying Code**
   Open a **local terminal** on your Mac (do not run this within the SSH session) and use `rsync` or `scp` to copy the files over.

   *Recommendation: Use `rsync` to sync everything automatically while ignoring your local `venv` and cached files:*
   ```bash
   cd /Users/fossilcreek/Documents/local_dev/community-garden-hotspot
   rsync -av --exclude 'venv' --exclude '__pycache__' ./ doug@woodhaven.local:~/community-garden-hotspot/
   ```

2. **Starting the Server on the Remote Device**
   Connect to your SSH terminal and run the server:
   ```bash
   ssh doug@woodhaven.local
   cd ~/community-garden-hotspot
   ./setup.sh  # Run this ONLY if you added new dependencies to requirements.txt
   ./run.sh    # Start the server!
   ```

3. **Accessing the Live Application**
   Once `./run.sh` indicates the server successfully started on the remote machine, access it by typing this URL in your web browser:
   👉 **http://woodhaven.local:5001/**

## Troubleshooting

- **"AttributeError: module 'app' has no attribute 'run'"**: Make sure `app/__init__.py` has `from app import models` instead of `import app.models` to avoid a python naming collision.
- **Port 5000 is in use**: Ensure you're running the application on `5001` by inspecting `wsgi.py`, as Macs utilize Port 5000 internally.
- **Lost SSH connection ("No such file or directory")**: If your terminal loses its connection to `woodhaven.local`, remember that SSH drops you back into your root `~` folder! Simply type `cd ~/community-garden-hotspot` before trying to execute `./run.sh`.
