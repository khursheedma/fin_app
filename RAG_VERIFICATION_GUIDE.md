# RAG Knowledge Base Verification Guide

## How to Verify Data is Retrieved from RAG Knowledge Base

When you ask "Explain Dollar-Cost Averaging", here's how to verify it's being retrieved from your knowledge base:

---

## Method 1: Run the Test Script (Recommended)

Run the dedicated test script:

```bash
python test_rag_retrieval.py
```

This will:
- ✅ Check if vector store is loaded
- ✅ Test retrieval with multiple queries
- ✅ Specifically verify Dollar-Cost Averaging content
- ✅ Show you exactly what's being retrieved

**Expected Output:**
```
🧪 RAG KNOWLEDGE BASE RETRIEVAL TEST
======================================================================
✅ Vector store found, loading...
✓ Vector store loaded from vector_store

RUNNING TEST QUERIES
======================================================================

📝 Query: 'Explain Dollar-Cost Averaging'
----------------------------------------------------------------------
✅ Found 3 relevant chunks:

  Result 1:
    Category: investment_strategies
    Relevance Score: 0.4523
    Content Preview:
    Investment Strategies:
        - Dollar-Cost Averaging: Investing fixed amounts regularly
            Example: Investing $500 monthly
            - Month 1: Stock at $50/share → Buy 10 shares...
```

---

## Method 2: Use Built-in Streamlit Test Feature

1. Run your app:
   ```bash
   streamlit run app.py
   ```

2. In the **sidebar**, scroll to **"🔍 RAG System Check"**

3. Click **"Test RAG"** button

4. You'll see:
   - Number of results found
   - Category of each result
   - Preview of content retrieved

**What to Look For:**
- ✅ Should show "RAG Working! Found 5 results"
- ✅ Category should be "investment_strategies"
- ✅ Preview should contain "Dollar-Cost Averaging" text

---

## Method 3: Check Terminal Debug Output (Live Testing)

I've added debug logging to your agents. When you run the app and ask "Explain Dollar-Cost Averaging":

1. Run app: `streamlit run app.py`
2. Ask in chat: "Explain Dollar-Cost Averaging"
3. **Check your terminal** where you ran `streamlit run app.py`

You'll see output like:

```
🔍 Vector Store Search Results for: 'Explain Dollar-Cost Averaging'
Found 3 chunks:
  1. Category: investment_strategies | Score: 0.4523
     Preview: Investment Strategies:
        - Dollar-Cost Averaging: Investing fixed amounts regularly...

  2. Category: basics | Score: 0.7821
     Preview: Stock Market Basics:
        - Stocks represent ownership in a company...

============================================================
🔍 RAG RETRIEVAL DEBUG
============================================================
Query: Explain Dollar-Cost Averaging

Retrieved Context (1245 chars):
Investment Strategies:
        - Dollar-Cost Averaging: Investing fixed amounts regularly
            Example: Investing $500 monthly
            - Month 1: Stock at $50/share → Buy 10 shares
            - Month 2: Stock at $40/share → Buy 12.5 shares
            - Month 3: Stock at $60/share → Buy 8.33 shares
            - Total invested: $1,500 for 30.83 shares
        - Average cost per share: $48.65
============================================================
```

---

## Method 4: Verify Response Content

The response from the LLM should include **specific details** from your knowledge base:

**✅ Good Response (Using RAG):**
> "Dollar-Cost Averaging is an investment strategy where you invest fixed amounts regularly.
> For example, if you invest $500 monthly:
> - Month 1: Stock at $50/share → Buy 10 shares
> - Month 2: Stock at $40/share → Buy 12.5 shares
> - Month 3: Stock at $60/share → Buy 8.33 shares
>
> Total invested: $1,500 for 30.83 shares, with an average cost per share of $48.65."

**❌ Bad Response (NOT Using RAG):**
> "Dollar-Cost Averaging is a strategy where you invest regularly over time,
> which can help reduce the impact of market volatility."

The first response uses **exact numbers and examples from your knowledge base**, proving RAG is working!

---

## What Each File Does

### Knowledge Flow:

1. **[knowledge_base.py](knowledge_base.py)** - Contains your financial knowledge
2. **[vector_store.py](vector_store.py)** - Converts knowledge to embeddings, stores in FAISS
3. **[agents.py](agents.py)** - Retrieves relevant context via `get_context()`
4. **LLM** - Uses retrieved context to generate response

### Key Code Locations:

- **Retrieval happens at:** [agents.py:28](agents.py#L28) - `self.vector_store.search(query, k=3)`
- **Context passed to LLM:** [agents.py:238](agents.py#L238) - `'context': rag_context`
- **Vector search logic:** [vector_store.py:62-86](vector_store.py#L62-L86)

---

## Troubleshooting

### If RAG is NOT working:

**Problem:** No results returned
```bash
# Rebuild vector store
python -c "
from config import Config
from knowledge_base import FINANCIAL_KNOWLEDGE
from vector_store import VectorStoreManager

config = Config()
vs = VectorStoreManager(config)
vs.build_knowledge_base(FINANCIAL_KNOWLEDGE)
vs.save()
print('✅ Vector store rebuilt!')
"
```

**Problem:** Results returned but not relevant
- Check embedding model in `config.py`
- Verify `OPENAI_API_KEY` is set
- Try increasing `k` parameter (number of chunks retrieved)

**Problem:** LLM not using retrieved context
- Check the system prompt in [agents.py:213-231](agents.py#L213-L231)
- Verify `{context}` placeholder exists
- Check debug output to confirm context is being passed

---

## Quick Verification Checklist

- [ ] Run `python test_rag_retrieval.py` - should show DCA content
- [ ] Click "Test RAG" in Streamlit sidebar - should find 5 results
- [ ] Ask "Explain Dollar-Cost Averaging" - check terminal for debug logs
- [ ] Response includes specific numbers ($500, $48.65, etc.)
- [ ] Debug shows `Category: investment_strategies`

---

## Expected Debug Output for "Explain Dollar-Cost Averaging"

```
🔍 Vector Store Search Results for: 'Explain Dollar-Cost Averaging'
Found 3 chunks:
  1. Category: investment_strategies | Score: 0.XXXX
     Preview: Investment Strategies:
        - Dollar-Cost Averaging: Investing fixed amounts regularly
            Example: ...

============================================================
🔍 RAG RETRIEVAL DEBUG
============================================================
Query: Explain Dollar-Cost Averaging

Retrieved Context (XXXX chars):
[Full content from knowledge_base.py showing DCA example with $500 monthly investments]
============================================================
```

If you see this output, **RAG is working correctly!** ✅
