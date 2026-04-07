# How the Policy Advisor Chatbot Works

## Understanding the System with Real Insurance Examples

This document explains how the chatbot provides personalized insurance recommendations based on uploaded policy documents and user profiles.

## The Core Question You Asked

> "How is it giving results based on DB? Suppose for an insurance company, plans are already created. We have to suggest from that which plan is suitable to the user based on their profile. Suppose one user has diabetes and is a smoker, so the term plan is different for them, and one with a healthier profile has a different plan, right?"

**Answer:** The system doesn't use a traditional database of pre-defined plans. Instead, it uses **document-based semantic search**. Here's how:

## How It Actually Works

### Step 1: Insurance Company Uploads Policy Documents

The insurance company (or you, for testing) uploads PDF files containing actual policy details. These PDFs contain:

**Example: Term_Plan_A.pdf**
```
BrightRock Term Life Insurance - Plan A

ELIGIBILITY:
- Age: 25-60 years
- Medical exam required for all applicants
- Accepts applicants with pre-existing conditions (diabetes, heart disease)

PREMIUMS:
- Non-smoker (healthy): $100/month
- Non-smoker (with diabetes): $150/month
- Smoker (healthy): $200/month
- Smoker (with diabetes): $250/month

COVERAGE:
- Death benefit: $500,000
- Terminal illness benefit: $100,000
- Covers natural death, accidents, and terminal illness
```

**Example: Term_Plan_B.pdf**
```
BrightRock Term Life Insurance - Plan B

ELIGIBILITY:
- Age: 18-55 years
- No medical exam required
- Does NOT accept pre-existing conditions
- Only for healthy individuals

PREMIUMS:
- Non-smoker: $80/month
- Smoker: $160/month

COVERAGE:
- Death benefit: $300,000
- Covers natural death and accidents only
- No terminal illness coverage
```

### Step 2: System Processes Documents

When PDFs are uploaded:

1. **Text Extraction**: PyPDFLoader extracts all text from the PDFs
2. **Chunking**: Text is split into 500-character chunks with 50-character overlap
   ```
   Chunk 1: "BrightRock Term Life Insurance - Plan A\n\nELIGIBILITY:\n- Age: 25-60 years\n- Medical exam required for all applicants\n- Accepts applicants with pre-existing conditions (diabetes, heart disease)\n\nPREMIUMS:\n- Non-smoker (healthy): $100/month\n- Non-smoker (with diabetes): $150/month"
   
   Chunk 2: "PREMIUMS:\n- Non-smoker (healthy): $100/month\n- Non-smoker (with diabetes): $150/month\n- Smoker (healthy): $200/month\n- Smoker (with diabetes): $250/month\n\nCOVERAGE:\n- Death benefit: $500,000"
   ```

3. **Embedding Generation**: Each chunk is converted to a 1536-dimensional vector
   ```
   Chunk 1 → [0.234, -0.456, 0.789, ..., 0.123]  (1536 numbers)
   Chunk 2 → [0.145, -0.234, 0.567, ..., 0.234]  (1536 numbers)
   ```

4. **FAISS Storage**: Vectors are stored in FAISS index for fast similarity search

### Step 3: User Asks a Question

**User Profile Example:**
```
"I am a 40-year-old smoker with diabetes and 2 dependents. Which policy suits me better?"
```

### Step 4: Semantic Search

1. **Question Embedding**: User's question is converted to a vector
   ```
   "I am a 40-year-old smoker with diabetes..." → [0.156, -0.345, 0.678, ..., 0.234]
   ```

2. **Similarity Search**: FAISS finds the 4 most similar document chunks
   ```
   Query vector: [0.156, -0.345, 0.678, ...]
   
   Compare with all stored chunks:
   - Chunk 1 (Plan A eligibility): Distance = 0.23 ✓ (very similar)
   - Chunk 2 (Plan A premiums): Distance = 0.25 ✓ (very similar)
   - Chunk 5 (Plan B eligibility): Distance = 0.45 ✓ (somewhat similar)
   - Chunk 8 (Plan B premiums): Distance = 0.48 ✓ (somewhat similar)
   - Other chunks: Distance > 0.5 (not similar)
   ```

3. **Retrieved Context**: Top 4 chunks are selected
   ```
   Context Chunk 1: "Plan A accepts applicants with pre-existing conditions (diabetes, heart disease)... Smoker with diabetes: $250/month"
   
   Context Chunk 2: "Plan A - Death benefit: $500,000, Terminal illness benefit: $100,000"
   
   Context Chunk 3: "Plan B - Does NOT accept pre-existing conditions. Only for healthy individuals"
   
   Context Chunk 4: "Plan B - Non-smoker: $80/month, Smoker: $160/month"
   ```

### Step 5: AI Generates Response

The AI (GPT-3.5-turbo) receives:

**System Prompt:**
```
You are an expert insurance advisor for BrightRock.

Context from policy documents:
---
Plan A accepts applicants with pre-existing conditions (diabetes, heart disease)... Smoker with diabetes: $250/month
---
Plan A - Death benefit: $500,000, Terminal illness benefit: $100,000
---
Plan B - Does NOT accept pre-existing conditions. Only for healthy individuals
---
Plan B - Non-smoker: $80/month, Smoker: $160/month
```

**User Message:**
```
I am a 40-year-old smoker with diabetes and 2 dependents. Which policy suits me better?
```

**AI Response:**
```
Based on the policy documents, I recommend **Plan A** for your situation. Here's why:

1. **Eligibility**: Plan A explicitly accepts applicants with pre-existing conditions like diabetes, while Plan B does NOT accept pre-existing conditions. This makes Plan B unavailable to you.

2. **Premium**: As a smoker with diabetes, your premium for Plan A would be $250/month.

3. **Coverage**: Plan A offers:
   - $500,000 death benefit (important for your 2 dependents)
   - $100,000 terminal illness benefit (additional protection)

4. **Medical Exam**: Plan A requires a medical exam, but this is standard for applicants with pre-existing conditions.

**Recommendation**: Plan A is your only viable option given your diabetes. While the premium is higher due to smoking and diabetes, it provides comprehensive coverage for your dependents.

**Follow-up question**: Have you considered quitting smoking? This could reduce your premium from $250/month to $150/month (a savings of $1,200/year).
```

## Why This Approach Works

### 1. No Hard-Coded Rules

Traditional approach (what you might expect):
```python
# ❌ Hard-coded rules - inflexible
if user.has_diabetes and user.is_smoker:
    return "Plan A"
elif user.is_healthy:
    return "Plan B"
```

Our approach:
```python
# ✅ Semantic search - flexible and intelligent
context = search_faiss(user_question)  # Finds relevant policy sections
response = ai_agent(context, user_question)  # AI reasons about context
```

### 2. Handles Complex Scenarios

**Scenario 1: User with diabetes (smoker)**
- FAISS retrieves: Plan A eligibility, Plan A premiums for diabetics
- AI recommends: Plan A ($250/month)
- Reasoning: Only plan that accepts pre-existing conditions

**Scenario 2: Healthy user (non-smoker)**
- FAISS retrieves: Plan B eligibility, Plan B premiums, Plan A premiums
- AI recommends: Plan B ($80/month) or Plan A ($100/month)
- Reasoning: Both eligible, Plan B is cheaper but less coverage

**Scenario 3: User with heart disease (non-smoker)**
- FAISS retrieves: Plan A eligibility (accepts heart disease), Plan B exclusions
- AI recommends: Plan A ($150/month)
- Reasoning: Plan B excludes pre-existing conditions

### 3. Natural Language Understanding

The system understands variations:
- "I'm a smoker with diabetes" ✓
- "I smoke and have diabetic condition" ✓
- "I have diabetes and I'm a tobacco user" ✓
- "Diabetic smoker here" ✓

All these queries retrieve similar chunks because embeddings capture semantic meaning, not just keywords.

## Real-World Example Flow

### Complete Interaction

**User:** "Hi, I need life insurance"

**AI:** "Hello! I'd be happy to help you find the right life insurance policy. To provide the best recommendation, could you tell me:
1. Your age?
2. Do you smoke?
3. Do you have any pre-existing health conditions?
4. How many dependents do you have?"

**User:** "I'm 35, I smoke, I have diabetes, and I have 2 kids"

**System Process:**
1. Converts question to embedding
2. FAISS finds chunks mentioning: "smoker", "diabetes", "dependents", "age 35"
3. Retrieved chunks:
   - Plan A: "Accepts diabetes, smoker premium $250/month"
   - Plan A: "Death benefit $500,000"
   - Plan B: "Does not accept pre-existing conditions"

**AI:** "Based on your profile (35 years old, smoker, diabetes, 2 dependents), I recommend **Plan A**:

**Why Plan A:**
- ✓ Accepts applicants with diabetes (Plan B does not)
- ✓ Covers smokers
- ✓ $500,000 death benefit protects your 2 children
- ✓ Includes terminal illness benefit

**Your Premium:** $250/month

**Plan B is not available** to you because it excludes pre-existing conditions like diabetes.

**Money-saving tip:** If you quit smoking, your premium would drop to $150/month, saving you $1,200 per year!"

**User:** "What if I quit smoking in the future?"

**System Process:**
1. FAISS finds chunks about: "non-smoker premiums", "premium adjustments"
2. Retrieved chunks mention premium differences

**AI:** "Great question! If you quit smoking and remain smoke-free for 12 months, you can request a premium review. Your premium would be reduced from $250/month to $150/month. That's a $100/month savings ($1,200/year)!

You would need to:
1. Be smoke-free for 12 consecutive months
2. Provide a medical certificate
3. Pass a nicotine test

This is mentioned in Plan A's terms under 'Premium Adjustments'."

## Key Advantages

### 1. Flexibility
- Add new policies by uploading new PDFs (no code changes)
- Update existing policies by re-uploading (automatic re-indexing)
- Support any insurance type (life, health, auto, home)

### 2. Accuracy
- AI responses are grounded in actual policy documents
- Cites specific policy sections
- Reduces hallucination (making up information)

### 3. Natural Interaction
- Users describe their situation in natural language
- No need to fill out complex forms
- Conversational follow-up questions

### 4. Scalability
- FAISS handles millions of document chunks
- Fast search (<100ms for 5,000 chunks)
- Can support hundreds of policies

## Technical Deep Dive

### Why Embeddings Work

**Traditional keyword search:**
```
Query: "I have diabetes"
Matches: Documents containing exact words "diabetes"
Misses: Documents saying "diabetic condition", "blood sugar disease"
```

**Embedding-based search:**
```
Query: "I have diabetes"
Embedding: [0.23, -0.45, 0.67, ...]

Similar embeddings:
- "diabetic condition" → [0.24, -0.44, 0.68, ...] ✓ (distance: 0.05)
- "blood sugar disease" → [0.22, -0.46, 0.65, ...] ✓ (distance: 0.08)
- "pre-existing condition" → [0.25, -0.43, 0.69, ...] ✓ (distance: 0.10)
```

Embeddings capture semantic meaning, not just exact words.

### Why RAG (Retrieval-Augmented Generation)

**Without RAG (pure AI):**
```
User: "Which plan covers diabetes?"
AI: "Based on my training data, many plans cover diabetes..." ❌
Problem: AI might hallucinate or provide outdated information
```

**With RAG:**
```
User: "Which plan covers diabetes?"
System: Retrieves actual policy text: "Plan A accepts diabetes"
AI: "According to Plan A documentation, diabetes is covered..." ✓
Benefit: Response is grounded in real, current policy documents
```

## Summary

The system works by:
1. **Storing knowledge** in document chunks (not hard-coded rules)
2. **Finding relevant information** using semantic search (not keyword matching)
3. **Generating responses** based on retrieved context (not memorized training data)

This makes it:
- **Flexible**: Add/update policies without code changes
- **Accurate**: Responses based on actual documents
- **Intelligent**: Understands natural language and complex scenarios
- **Scalable**: Handles many policies and users

The key insight: **Instead of programming rules for every scenario, we let the AI read and reason about policy documents, just like a human insurance advisor would.**
