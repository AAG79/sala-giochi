#!/bin/bash
# Test runner for Alphabet Dino Adventure

echo "=========================================="
echo "Alphabet Dino Adventure - Test Runner"
echo "=========================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found"
    exit 1
fi

echo "Python version: $(python3 --version)"
echo ""

# Quick test first
echo "Running quick test..."
echo "------------------------------------------"
python3 tests/quick_test.py
QUICK_RESULT=$?

if [ $QUICK_RESULT -ne 0 ]; then
    echo ""
    echo "❌ Quick test failed. Not running full suite."
    exit 1
fi

echo ""
echo ""
echo "Running comprehensive test suite..."
echo "------------------------------------------"
python3 tests/test_game.py
FULL_RESULT=$?

echo ""
if [ $FULL_RESULT -eq 0 ]; then
    echo "✅ All tests passed!"
    echo ""
    echo "Ready to play! Run: python3 main.py"
else
    echo "❌ Some tests failed. Check output above."
fi

exit $FULL_RESULT
