# How to Run Apache HOP from Mac Terminal

## ✅ Quick Solution

The error you encountered is because Apache HOP requires Java 17, but your terminal is using Java 11. Here are three ways to fix this:

## Method 1: Use the Launcher Script (Recommended)

I've created a launcher script that handles the Java version automatically:

```bash
# Navigate to the project directory
cd /Users/kirkpy2khotmail.com/Developer/Cognizant/Apache_HOP

# Run HOP using the launcher (replaces hop-run.sh)
./hop-launcher.sh --help
./hop-launcher.sh --version
./hop-launcher.sh -f your_pipeline.hpl
```

## Method 2: Set Java 17 for Current Terminal Session

```bash
# Set Java 17 environment (temporary - for current session only)
export PATH="/opt/homebrew/opt/openjdk@17/bin:$PATH"
export JAVA_HOME="/opt/homebrew/opt/openjdk@17"

# Verify Java version
java -version

# Now you can run HOP normally
cd /Users/kirkpy2khotmail.com/Developer/Cognizant/Apache_HOP/hop
./hop-run.sh --help
```

## Method 3: Set Java 17 Permanently (Optional)

If you want Java 17 as your default, add these lines to your shell profile:

```bash
# For Zsh (macOS default)
echo 'export PATH="/opt/homebrew/opt/openjdk@17/bin:$PATH"' >> ~/.zshrc
echo 'export JAVA_HOME="/opt/homebrew/opt/openjdk@17"' >> ~/.zshrc

# Then restart your terminal or run:
source ~/.zshrc
```

## 🎯 Common HOP Commands

Once Java 17 is set up, you can use these commands:

```bash
# Show HOP version
./hop-run.sh --version

# Show help
./hop-run.sh --help

# Run a pipeline
./hop-run.sh -f /path/to/pipeline.hpl

# Run a workflow  
./hop-run.sh -f /path/to/workflow.hwf

# Run with debug logging
./hop-run.sh -f /path/to/pipeline.hpl -l DEBUG

# Run with parameters
./hop-run.sh -f /path/to/pipeline.hpl -p PARAM1=value1,PARAM2=value2
```

## 🚀 Test Your Setup

Try running this to verify everything works:

```bash
# Using the launcher script
./hop-launcher.sh --version

# Or using direct method
cd hop && export PATH="/opt/homebrew/opt/openjdk@17/bin:$PATH" && ./hop-run.sh --version
```

## 🔍 Troubleshooting

**If you still get the Java version error:**
1. Make sure you've installed OpenJDK 17: `brew install openjdk@17`
2. Verify the installation: `ls /opt/homebrew/opt/openjdk@17/bin/java`
3. Use the full path if needed: `/opt/homebrew/opt/openjdk@17/bin/java -version`

**Expected output when working:**
```
openjdk version "17.0.16" 2025-07-15
OpenJDK Runtime Environment Homebrew (build 17.0.16+0)
```

## 📋 Quick Reference

| Script | Purpose | Example |
|--------|---------|---------|
| `hop-run.sh` | Run pipelines/workflows | `./hop-run.sh -f pipeline.hpl` |
| `hop-gui.sh` | Launch HOP GUI | `./hop-gui.sh` |
| `hop-server.sh` | Start HOP Server | `./hop-server.sh` |
| `hop-conf.sh` | Configuration tool | `./hop-conf.sh` |

**Your Apache HOP is now ready to use! 🎉**