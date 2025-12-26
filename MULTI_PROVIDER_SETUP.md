# MedMind AI Doctor - Multi-Provider Configuration Guide

## 🚀 New Multi-Provider Vision Support

Your MedMind AI Doctor now supports **multiple AI providers** with **actual vision capabilities**! This upgrade solves the image processing issues by supporting providers that have working vision models.

## 🔧 Quick Setup

### 1. Copy Model Configuration
```bash
# Copy the model configuration template
copy .env.models .env.models.backup
```

### 2. Choose Your Provider
Edit `.env` file and add:
```env
# Choose your AI provider
AI_PROVIDER=openai  # Recommended for vision
# AI_PROVIDER=google    # Free tier available
# AI_PROVIDER=anthropic # Claude with vision
# AI_PROVIDER=groq      # Text-only (no vision)
```

### 3. Add API Keys
Choose one of these providers and add the corresponding API key:

#### OpenAI (Recommended for Vision) 🏆
```env
OPENAI_API_KEY=sk-your-key-here
```
- **Pros**: Best vision analysis, most reliable
- **Cons**: Paid service
- **Vision**: ✅ Excellent (GPT-4V)

#### Google Gemini (Free Option) 🆓
```env
GOOGLE_API_KEY=your-google-ai-key-here
```
- **Pros**: Free tier available, good vision
- **Cons**: Rate limits on free tier
- **Vision**: ✅ Good (Gemini 1.5 Flash)

#### Anthropic Claude 🧠
```env
ANTHROPIC_API_KEY=your-anthropic-key-here
```
- **Pros**: Strong reasoning, good vision
- **Cons**: Paid service
- **Vision**: ✅ Good (Claude 3)

#### Groq (Current, Text-Only) ⚡
```env
GROQ_API_KEY=your-groq-key-here
```
- **Pros**: Very fast, currently working for text
- **Cons**: No vision support currently
- **Vision**: ❌ None

## 🔄 Automatic Fallback System

Enable automatic fallback to other providers if your primary fails:

```env
# Enable fallback system
ENABLE_FALLBACK=true
FALLBACK_PROVIDERS=groq,openai,google

# Configure fallback behavior for vision
VISION_FALLBACK_MODE=description_based  # Options: description_based, text_only, error
```

## 📋 Complete Configuration Example

Add to your `.env` file:
```env
# === EXISTING CONFIG (keep these) ===
GROQ_API_KEY=your-groq-api-key-here
LOCATIONIQ_API_KEY=your-locationiq-api-key-here

# === NEW MULTI-PROVIDER CONFIG ===
# Primary provider - choose one
AI_PROVIDER=openai

# Add API keys for providers you want to use
OPENAI_API_KEY=sk-your-openai-key-here
GOOGLE_API_KEY=your-google-ai-key-here
ANTHROPIC_API_KEY=your-anthropic-key-here

# Fallback configuration
ENABLE_FALLBACK=true
FALLBACK_PROVIDERS=groq,google
VISION_FALLBACK_MODE=description_based
```

## 🧪 Testing Your Setup

Run the test to verify your configuration:
```bash
python brain_of_the_doctor.py
```

You should see:
```
=================================================================
MedMind AI Doctor - Multi-Provider Testing
=================================================================
🔧 Current AI Provider: OPENAI
🔧 Text Model: gpt-4o-mini
🔧 Vision Model: gpt-4o
🔧 Vision Support: ✅ Yes
🔧 API Key Available: ✅ Yes
🔧 Fallback Providers: groq, google
```

## 🆓 Free Options

### Google Gemini (Best Free Option)
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a free API key
3. Add to `.env`: `GOOGLE_API_KEY=your-key-here`
4. Set: `AI_PROVIDER=google`

**Free Tier Limits**:
- 15 requests per minute
- 32,000 tokens per minute
- 1,500 requests per day

### Ollama (Completely Free, Local)
For completely free local processing:
1. Install [Ollama](https://ollama.ai/)
2. Run: `ollama pull llava:7b`
3. Set: `AI_PROVIDER=ollama`

## 🔀 Switching Providers

To switch providers, just change the `AI_PROVIDER` setting:

```bash
# Use OpenAI for best quality
AI_PROVIDER=openai

# Use Google for free tier
AI_PROVIDER=google

# Use Groq for text-only (current working)
AI_PROVIDER=groq

# Use Anthropic for Claude
AI_PROVIDER=anthropic
```

## 🛠️ Model Customization

Override default models in `.env`:
```env
# OpenAI model override
OPENAI_TEXT_MODEL=gpt-4o-mini
OPENAI_VISION_MODEL=gpt-4o

# Google model override
GOOGLE_TEXT_MODEL=gemini-1.5-flash
GOOGLE_VISION_MODEL=gemini-1.5-flash
```

## 🐛 Troubleshooting

### No Vision Analysis
- ✅ Check `AI_PROVIDER` is set to openai, google, or anthropic
- ✅ Verify API key is valid
- ✅ Ensure `VISION_FALLBACK_MODE=description_based` for graceful degradation

### API Errors
- ✅ Check API key has sufficient credits/quota
- ✅ Enable fallback: `ENABLE_FALLBACK=true`
- ✅ Add multiple providers in `FALLBACK_PROVIDERS`

### Rate Limits
- ✅ Use fallback providers: `FALLBACK_PROVIDERS=groq,google,openai`
- ✅ Space out requests in your application

## 🎯 Recommended Configurations

### Development (Free)
```env
AI_PROVIDER=google
GOOGLE_API_KEY=your-free-key
ENABLE_FALLBACK=true
FALLBACK_PROVIDERS=groq
```

### Production (Best Quality)
```env
AI_PROVIDER=openai
OPENAI_API_KEY=your-paid-key
ENABLE_FALLBACK=true
FALLBACK_PROVIDERS=google,anthropic
```

### High Volume (Cost-Effective)
```env
AI_PROVIDER=google
GOOGLE_API_KEY=your-paid-key
ENABLE_FALLBACK=true
FALLBACK_PROVIDERS=openai,groq
```

## 🔮 What This Fixes

✅ **Image Analysis**: Now works with OpenAI GPT-4V, Google Gemini, Claude  
✅ **Medical Images**: X-rays, skin conditions, lab reports properly analyzed  
✅ **Automatic Fallback**: Switches providers if one fails  
✅ **Cost Control**: Use free tiers and fallback to paid when needed  
✅ **Easy Switching**: Change providers with one setting  
✅ **Future-Proof**: When Groq adds vision, just switch back  

## 🚨 Important Notes

1. **Vision Analysis**: Only works with OpenAI, Google, or Anthropic
2. **Groq**: Currently text-only, but fallback system handles this gracefully
3. **API Keys**: Keep your keys secure, don't commit to version control
4. **Costs**: Monitor usage, especially with OpenAI GPT-4V
5. **Rate Limits**: Free tiers have limits, paid tiers recommended for production

Your MedMind AI Doctor now has **real vision capabilities**! 🎉
