# ✅ FIXED: Virtual Environment Commands

## The Problem
You were getting `No module named 'anthropic'` because you were using system Python instead of the virtual environment Python.

## ✅ SOLUTIONS (Choose Any)

### **Option 1: Use Virtual Environment Python Directly** (Recommended)
```bash
# Navigate to project directory first
cd /Users/rxv/Documents/Coding/Projects/LangchainAiAgentDemo

# Sample tests with full terminal output
.venv/bin/python -m pytest agent/tests/test_sample.py -v --no-cov

# Full three-agent demo with live output  
.venv/bin/python run_live_demo.py --full

# Quick test verification
.venv/bin/python run_live_demo.py --quick

# All tests
.venv/bin/python -m pytest agent/tests/ -v --no-cov
```

### **Option 2: Activate Virtual Environment First**
```bash
# Activate the virtual environment
source .venv/bin/activate

# Now you can use 'python' normally
python -m pytest agent/tests/test_sample.py -v --no-cov
python run_live_demo.py --full
python run_live_demo.py --quick

# When done
deactivate
```

### **Option 3: Use the Activation Script**
```bash
# Make it executable (run once)
chmod +x activate_and_run.sh

# Run the full demo
./activate_and_run.sh

# Or run specific commands
./activate_and_run.sh python -m pytest agent/tests/test_sample.py -v --no-cov
```

## 🚀 **START HERE - Most Important Commands**

### **1. See Full Agent Collaboration Live**
```bash
.venv/bin/python run_live_demo.py --full
```
**This shows the complete three-agent flow with live terminal output!**

### **2. Quick Test Verification**
```bash
.venv/bin/python run_live_demo.py --quick
```

### **3. Run the Sample Tests**
```bash
.venv/bin/python -m pytest agent/tests/test_sample.py -v --no-cov
```

## 🎯 **Expected Output**

When you run the agent demo, you'll see:
- 📋 **Planner** analyzing the task
- 💻 **Coder** implementing solution  
- 🔧 **Implementation** being applied
- 🧪 **Tests** running and results
- 🔍 **Reviewer** evaluating everything
- **Complete conversation in your terminal!**

When you run tests, you'll see:
```
test_reverse_words_basic PASSED              [ 25%]
test_reverse_words_single_word PASSED        [ 50%] 
test_reverse_words_empty PASSED              [ 75%]
test_reverse_words_multiple_spaces PASSED    [100%]

============================== 4 passed in 0.04s ===============================
```

## 🔧 Troubleshooting

If you still get import errors:
```bash
# Check virtual environment is working
.venv/bin/python -c "import anthropic; print('✅ anthropic available')"

# Reinstall if needed
.venv/bin/pip install -e ".[dev]"
```

**Bottom line: Always use `.venv/bin/python` instead of just `python`!**