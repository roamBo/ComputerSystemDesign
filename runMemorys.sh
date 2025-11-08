#!/bin/bash

# Batch execution script for all 6 memory configurations
# This script runs each configuration sequentially and renames the output files

echo "=========================================="
echo "GEM5 MEMORY CONFIGURATION BATCH EXECUTION"
echo "=========================================="
echo "Start time: $(date)"
echo ""

# Configuration files
CONFIG_FILES=(
    "S1600_8_8.py"
    "S2133_8_8.py"
    "S1600_1_32.py"
    "M1600_8_8.py"
    "M2133_8_8.py"
    "M1600_1_32.py"
)

# Gem5 executable path (adjust if needed)
GEM5_EXEC="$HOME/gem5/build/RISCV/gem5.opt"

# Check if gem5 executable exists
if [ ! -f "$GEM5_EXEC" ]; then
    echo "Error: Gem5 executable not found at $GEM5_EXEC"
    echo "Please adjust the GEM5_EXEC path in this script"
    exit 1
fi

# Counter for successful runs
SUCCESSFUL=0
TOTAL=${#CONFIG_FILES[@]}

echo "Found $TOTAL configuration files"
echo "Gem5 executable: $GEM5_EXEC"
echo ""

# Create results directory
RESULTS_DIR="memory_results"
mkdir -p "$RESULTS_DIR"

# Run each configuration
for i in "${!CONFIG_FILES[@]}"; do
    CONFIG_FILE="${CONFIG_FILES[$i]}"
    CONFIG_NUM=$((i+1))
    
    echo "=========================================="
    echo "Running configuration $CONFIG_NUM/$TOTAL: $CONFIG_FILE"
    echo "Start time: $(date '+%H:%M:%S')"
    echo "=========================================="
    
    # Check if config file exists
    if [ ! -f "$CONFIG_FILE" ]; then
        echo "Error: Configuration file $CONFIG_FILE not found"
        continue
    fi
    
    # Remove existing m5out directory if it exists
    if [ -d "m5out" ]; then
        rm -rf m5out
    fi
    
    # Run the configuration
    $GEM5_EXEC $CONFIG_FILE
    
    # Check if simulation was successful
    if [ $? -eq 0 ]; then
        # Check if stats.txt was created
        if [ -f "m5out/stats.txt" ]; then
            # Create a descriptive name for the stats file
            CONFIG_NAME=$(echo "$CONFIG_FILE" | sed 's/.py//')
            NEW_STATS_FILE="${RESULTS_DIR}/stats_${CONFIG_NAME}.txt"
            
            # Copy and rename the stats file
            cp m5out/stats.txt "$NEW_STATS_FILE"
            
            # Also copy config.ini for reference
            if [ -f "m5out/config.ini" ]; then
                cp m5out/config.ini "${RESULTS_DIR}/config_${CONFIG_NAME}.ini"
            fi
            
            echo "Results saved to: $NEW_STATS_FILE"
            SUCCESSFUL=$((SUCCESSFUL+1))
        else
            echo "Warning: No stats.txt found in m5out directory"
        fi
    else
        echo "Configuration $CONFIG_NUM failed"
    fi
    
    echo ""
    
    # Pause between configurations (optional)
    if [ $CONFIG_NUM -lt $TOTAL ]; then
        echo "Waiting 2 seconds before next configuration..."
        sleep 2
        echo ""
    fi
done

echo "=========================================="
echo "Batch execution completed!"
echo "End time: $(date)"
echo "Successful runs: $SUCCESSFUL/$TOTAL"
echo "=========================================="

# List all results files
echo ""
echo "Results files created:"
ls -la "$RESULTS_DIR"/
