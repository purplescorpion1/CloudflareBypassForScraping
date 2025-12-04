# Cloudflare Bypasser for Daddylive Script

This project integrates a Cloudflare bypasser into a Python script that scrapes Daddylive for stream URLs and generates an M3U playlist. This document provides instructions on how to set up and run the integrated script without using Docker.

## 1. Setup and Installation

Before you can run the script, you need to install the required Python packages for both the Cloudflare bypasser and the Daddylive script.

### 1.1. Install Dependencies

Open your terminal and run the following command to install the necessary packages:

```bash
pip install -r daddylive_requirements.txt
```

You will also need to install the Playwright browser dependencies:

```bash
python -m playwright install --with-deps
```

## 2. Running the Application

To run the integrated script, you need to first start the Cloudflare bypasser server and then execute the `cloudflare_daddylive.py` script.

### 2.1. Run the Cloudflare Bypasser Server

The Cloudflare bypasser server runs in the background and handles any Cloudflare challenges that the script might encounter.

**In a new terminal window**, run the following command to start the server:

```bash
python daddylive_server.py
```

This will start the server. Keep this terminal window open while you run the script.

### 2.2. Run the Integrated Daddylive Script

Once the bypasser server is running, **open a second terminal window** and run the following command:

```bash
python cloudflare_daddylive.py
```

The script will now route all its HTTP requests through the bypasser server, which will handle any Cloudflare challenges that arise. The script will then generate a `dlproxy.m3u` file in the same directory, which you can use with a media player that supports M3U playlists.

## 3. Summary of Commands

Here is a summary of the commands you'll need to run, in order:

```bash
# 1. Install dependencies
pip install -r daddylive_requirements.txt
python -m playwright install --with-deps

# 2. In a new terminal, run the bypasser server
python daddylive_server.py

# 3. In a second terminal, run the integrated script
python cloudflare_daddylive.py
```

That's it! You should now be able to run your script without being blocked by Cloudflare.
