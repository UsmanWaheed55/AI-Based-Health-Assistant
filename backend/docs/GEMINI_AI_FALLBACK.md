# Gemini AI Fallback Feature

## Overview

The Gemini AI Fallback feature provides intelligent symptom analysis powered by Google's Gemini AI when the database-driven symptom matching system returns no results. This ensures users always receive helpful medical guidance, even for symptom combinations not present in the database.

## Architecture

### Components

1. **GeminiService** (`app/infrastructure/ai/gemini_service.py`)
   - Manages communication with Gemini AI API
   - Handles async HTTP requests, JSON parsing, and error handling
   - Provides medical triage prompts with strict JSON output format

2. **SymptomAnalysisService Integration** (`app/application/services/symptom_analysis_service.py`)
   - Triggers Gemini fallback when:
     - No symptoms match in database (`not matched_symptoms`)
     - No conditions match for found symptoms (`not condition_matches`)
   - Maps Gemini responses to `ConditionMatch` schema
   - Maintains existing emergency checks and validation

3. **API Endpoint Configuration** (`app/presentation/api/v1/symptom_checks.py`)
   - Injects `GeminiService` into dependency chain
   - Reads configuration from settings

## Configuration

### Environment Variables

Add to `.env` file:

```bash
# Optional: Gemini AI Fallback
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.0-flash-exp
```

### Settings

Defined in `app/infrastructure/config/settings.py`:

```python
gemini_api_key: str | None = None  # Optional
gemini_model: str = "gemini-2.0-flash-exp"  # Default model
```

## How It Works

### 1. Normal Flow

```
User enters symptoms
  ↓
Normalize symptoms (Urdu → English)
  ↓
Check emergency rules (priority)
  ↓
Find matching symptoms in database
  ↓
Rank conditions by confidence
  ↓
Return top 5 conditions
```

### 2. Fallback Flow (No DB Matches)

```
No matching symptoms in database
  ↓
Trigger Gemini AI fallback
  ↓
Build medical triage prompt
  ↓
Call Gemini API (async, 10s timeout)
  ↓
Parse JSON response
  ↓
Map to ConditionMatch objects
  ↓
Return AI-generated conditions
```

### 3. Fallback Flow (No Condition Matches)

```
Symptoms found but no conditions match
  ↓
Trigger Gemini AI fallback
  ↓
Return AI-generated conditions
```

## API Response Structure

### Authentication Method

The Gemini service uses **header-based authentication** (Google AI Studio's AQ Authorization keys):

```python
headers = {
    "x-goog-api-key": api_key,
    "Content-Type": "application/json"
}
```

This replaces the older `?key={api_key}` query parameter method to prevent 404 errors with newer API keys.

### Gemini AI Response Format

```json
{
  "conditions": [
    {
      "condition_name": "Seasonal Allergies",
      "common_name": "Hay Fever",
      "confidence_score": 0.72,
      "severity": "mild",
      "matched_symptoms": ["sneezing", "runny nose", "itchy eyes"],
      "recommended_specialist": "Allergist"
    }
  ]
}
```

### Mapped to ConditionMatch

```python
ConditionMatch(
    condition_id=uuid4(),  # Generated for Pydantic validation
    condition_name="Seasonal Allergies",
    common_name="Hay Fever",
    confidence_score=0.72,
    severity="mild",
    matched_symptoms=["sneezing", "runny nose", "itchy eyes"],
    recommended_specialist="Allergist"
)
```

### User Response (AI-Generated)

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "reported_symptoms": ["sneezing", "runny nose", "itchy eyes"],
  "is_emergency": false,
  "triage_level": 1,
  "triage_label": "LEVEL_1_SELF_CARE",
  "possible_conditions": [
    {
      "condition_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
      "condition_name": "Seasonal Allergies",
      "common_name": "Hay Fever",
      "confidence_score": 0.72,
      "severity": "mild",
      "matched_symptoms": ["sneezing", "runny nose", "itchy eyes"],
      "recommended_specialist": "Allergist"
    }
  ],
  "medical_disclaimer": "This is not a substitute for professional medical advice... [AI-generated analysis]",
  "created_at": "2027-01-01T17:30:00Z"
}
```

Note: The disclaimer includes `[AI-generated analysis]` suffix to indicate AI-powered results.

## Error Handling

The Gemini fallback handles errors gracefully:

1. **No API Key**: Logs warning, returns empty list
2. **API Timeout** (10s): Logs error, returns empty list
3. **HTTP Error** (401, 404, 429, 500, etc.): Logs error with full response body for debugging, returns empty list
4. **Invalid JSON**: Logs error with raw response, returns empty list
5. **Missing Fields**: Skips invalid conditions, returns valid ones
6. **Network Failure**: Logs error, returns empty list

### Enhanced Error Logging

When HTTP errors occur, the service logs:
- Status code (e.g., 404, 429, 500)
- Full response body from Google's API
- **API keys are never logged** to prevent security leaks

Example error log:
```
ERROR Gemini API HTTP 404 error. Response body: {"error": {"code": 404, "message": "Method not found", ...}}
```

If Gemini fails, the system falls back to returning an empty conditions list with appropriate messaging.

## Security & Privacy

- **API Key**: Stored in environment variables, never exposed to client
- **Data Transmission**: Symptoms sent to Gemini API over HTTPS
- **No PII**: Only symptom names are sent, no user identity or personal data
- **Audit Trail**: All symptom checks (including AI-generated) are logged in database
- **Disclaimer**: AI responses clearly marked with `[AI-generated analysis]`

## Performance

- **Timeout**: 10 seconds per API call
- **Caching**: Not implemented (consider for production)
- **Rate Limiting**: Managed by Google Cloud quota
- **Async**: Non-blocking async/await pattern
- **Fallback Position**: Only triggered when DB returns no results

## Testing

Comprehensive unit tests in `tests/unit/test_gemini_fallback.py`:

### GeminiService Tests (12 tests)
- ✅ Service initialization
- ✅ API key validation
- ✅ Successful API calls
- ✅ HTTP error handling
- ✅ Timeout handling
- ✅ JSON parsing (clean, markdown fences)
- ✅ Invalid JSON handling

### Integration Tests (4 tests)
- ✅ Successful fallback conversion to ConditionMatch
- ✅ No GeminiService handling
- ✅ API failure handling
- ✅ Missing fields handling

Run tests:
```bash
cd backend
pytest tests/unit/test_gemini_fallback.py -v
```

## Monitoring & Observability

The implementation includes structured logging:

```python
logger.info(f"No DB matches for symptoms: {normalized_symptoms}, trying Gemini fallback")
logger.info(f"Gemini AI returned {len(gemini_conditions)} conditions")
logger.warning("Gemini API key not configured, skipping AI fallback")
logger.error(f"Gemini AI fallback failed: {e}", exc_info=True)
```

Monitor these logs to track:
- Fallback trigger frequency
- API success/failure rates
- Response latency
- Common unmatched symptoms

## Production Considerations

### Before Deploying

1. **Set API Key**: Add `GEMINI_API_KEY` to production environment
2. **Monitor Costs**: Track Gemini API usage and costs
3. **Rate Limiting**: Implement client-side rate limiting if needed
4. **Caching**: Consider caching common symptom combinations
5. **A/B Testing**: Compare DB vs AI results for quality
6. **User Feedback**: Collect feedback on AI-generated diagnoses

### Recommended Settings

```bash
# Production .env
GEMINI_API_KEY=your_production_api_key_here
GEMINI_MODEL=gemini-2.0-flash-exp  # Or latest stable model
```

### Cost Management

- Gemini API pricing: ~$0.00125 per 1K characters
- Average request: ~500 characters prompt + response
- Cost per request: ~$0.0006 (less than 1 cent)
- 10,000 fallback requests/month: ~$6

## Future Enhancements

1. **Response Caching**: Cache common symptom combinations
2. **Multi-Language**: Support Urdu prompts directly
3. **Confidence Tuning**: Adjust confidence scores based on AI certainty
4. **Hybrid Mode**: Combine DB and AI results
5. **Fine-Tuning**: Train custom medical triage model
6. **Recommendation Generation**: Generate self-care recommendations
7. **Follow-Up Questions**: Ask clarifying questions for ambiguous symptoms

## Troubleshooting

### Gemini Fallback Not Triggering

Check:
1. Is `GEMINI_API_KEY` set in environment?
2. Are symptoms matching in database? (Fallback only triggers when DB returns nothing)
3. Check logs for `"trying Gemini fallback"` message

### API Errors

Common issues:
- **401 Unauthorized**: Invalid API key
- **404 Not Found**: Usually means using old query-parameter auth method (now fixed to use headers)
- **429 Rate Limited**: Exceeded API quota
- **500 Server Error**: Gemini service down (retry)
- **Timeout**: Network latency (check timeout setting)

The service logs the full error response body to help diagnose issues quickly.

### Invalid JSON Responses

The parser handles:
- Markdown code fences (```json ... ```)
- Plain fences (``` ... ```)
- Extra whitespace
- Missing fields (logs warning, skips condition)

## References

- [Gemini API Documentation](https://ai.google.dev/docs)
- [FastAPI Async Guide](https://fastapi.tiangolo.com/async/)
- [httpx Library](https://www.python-httpx.org/)
- [Pydantic Validation](https://docs.pydantic.dev/)

## Support

For issues or questions:
1. Check logs for error messages
2. Review this documentation
3. Test with `pytest tests/unit/test_gemini_fallback.py`
4. Contact: development team

---

**Last Updated**: January 1, 2027  
**Version**: 1.0.0  
**Status**: Production Ready ✅
