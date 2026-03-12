#!/bin/bash
# Apache HOP Launcher Script with Java 17
# Ensures the correct Java version is used when running HOP

# Set Java 17 environment
export PATH="/opt/homebrew/opt/openjdk@17/bin:$PATH"
export JAVA_HOME="/opt/homebrew/opt/openjdk@17"

# Navigate to HOP directory
HOP_DIR="/Users/kirkpy2khotmail.com/Developer/Cognizant/Apache_HOP/hop"
cd "$HOP_DIR" || exit 1

# Display current Java version
echo "🔧 Using Java version:"
java -version
echo ""

# Run HOP with provided arguments
echo "🚀 Launching Apache HOP..."
./hop-run.sh "$@"