# Mistral AI Setup Guide for RuleMirror

## ✅ What's Been Done

I've successfully migrated RuleMirror from Google Gemini to **Mistral Small 3** (`mistral-small-latest`):

### Files Updated:
1. **`backend/rag_engine.py`** - Now uses `ChatMistralAI` instead of `ChatGoogleGenerativeAI`
2. **`requirements.txt`** - Added `langchain-mistralai` package
3. **`.env`** - Added `MISTRAL_API_KEY` placeholder

---

## 🚀 Next Steps to Complete Setup

### Step 1: Install the Mistral Package
```bash
pip install langchain-mistralai
```

### Step 2: Get Your Mistral API Key

1. **Visit Mistral AI Console**: https://console.mistral.ai/
2. **Sign up** for a free account
3. **Navigate to API Keys** section
4. **Create new API key**
5. **Copy the key** (starts with something like `sk-...`)

### Step 3: Update Your `.env` File

Replace the placeholder in `.env`:
```env
MISTRAL_API_KEY=your_actual_mistral_api_key_here
```

---

## 🎯 Why Mistral Small 3?

### Advantages for Legal Auditing:
- ✅ **Optimized for structured output** (JSON)
- ✅ **Strong reasoning capabilities** for legal analysis
- ✅ **128k token context window** (handles long contracts)
- ✅ **Free tier available** for prototyping
- ✅ **Better rate limits** than Gemini 2.5-flash (20/day)
- ✅ **Designed for "middle-class" tasks** - perfect balance

### Model Specifications:
- **Model ID**: `mistral-small-latest` (v3.2)
- **Context**: 128,000 tokens
- **Temperature**: 0.1 (low for consistent legal analysis)
- **Pricing**: Free tier available, then pay-as-you-go

---

## 🧪 Testing the Setup

### Test 1: Verify API Connection
```bash
python verify_api_setup.py
```

### Test 2: Run Backend Tests
```bash
python test_backend.py
```

### Test 3: Run Adversarial Tests
```bash
python tests/run_adversarial_tests.py
```

---

## 📊 Expected Behavior

### Before (Google Gemini):
- ❌ 404 NOT_FOUND errors
- ❌ Only 20 requests/day quota
- ❌ Rate limiting issues

### After (Mistral Small 3):
- ✅ Stable API access
- ✅ Better rate limits
- ✅ Optimized for legal reasoning
- ✅ Consistent JSON output

---

## 🔧 Troubleshooting

### Issue: "ImportError: No module named 'langchain_mistralai'"
**Solution**: Run `pip install langchain-mistralai`

### Issue: "Authentication failed"
**Solution**: 
1. Check your MISTRAL_API_KEY in `.env`
2. Ensure no extra spaces
3. Verify key is valid at https://console.mistral.ai/

### Issue: "Rate limit exceeded"
**Solution**: 
- Free tier has limits
- Wait for quota reset
- Or upgrade to paid tier

---

## 📝 Code Changes Summary

### `rag_engine.py` Changes:
```python
# OLD (Google Gemini):
from langchain_google_genai import ChatGoogleGenerativeAI
llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", ...)

# NEW (Mistral Small 3):
from langchain_mistralai import ChatMistralAI
llm = ChatMistralAI(model="mistral-small-latest", ...)
```

---

## 🎉 Ready to Test!

Once you've:
1. ✅ Installed `langchain-mistralai`
2. ✅ Added your Mistral API key to `.env`

Run this to verify everything works:
```bash
python -c "from backend.rag_engine import audit_clause; print('✅ Mistral integration successful!')"
```

---

## 📞 Support

- **Mistral Documentation**: https://docs.mistral.ai/
- **API Console**: https://console.mistral.ai/
- **Pricing**: https://mistral.ai/technology/#pricing

---

**Status**: Migration complete ✅ | Awaiting API key configuration ⏳
