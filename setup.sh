#!/bin/bash
echo "Setting up Garden Commons environment..."
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo "Setup complete. Run './run.sh' to start the application."
