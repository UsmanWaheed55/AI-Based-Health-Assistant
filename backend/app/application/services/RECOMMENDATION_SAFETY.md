# Recommendation Service Safety Mechanisms

## Overview

The `RecommendationService` is designed with multiple safety layers to ensure users receive appropriate guidance without risk of harm from missing or incorrect data.

## Safety Mechanisms

### 1. Medical Disclaimer (Always Included)

Every response includes a comprehensive medical disclaimer:

```python
MEDICAL_DISCLAIMER = (
    "IMPORTANT MEDICAL DISCLAIMER: This is not a medical diagnosis or treatment plan. "
    "These recommendations are for informational purposes only and should not replace "
    "professional medical advice. Always consult a qualified healthcare professional "
    "for proper medical assessment, diagnosis, and treatment. If you are experiencing "
    "a medical emergency, call emergency services immediately (911 in the US)."
)
```

**Location in Response**: `medical_disclaimer` field (always present)

---

### 2. Severity-Based Fallback Guidance

When no specific recommendations exist in the database, the service provides safe, severity-appropriate guidance:

#### LOW Severity
- Suggests self-care with monitoring
- Advises consultation if symptoms persist/worsen
- **Never claims** condition will self-resolve

#### MODERATE Severity
- Recommends scheduling healthcare provider appointment
- Emphasizes symptom monitoring
- Suggests not delaying care

#### HIGH Severity
- Instructs to seek **prompt** medical attention
- Recommends urgent care or immediate provider contact
- Warns against delaying care

#### CRITICAL Severity
- **Immediate emergency response**: Call 911
- Explicit "medical emergency" language
- Instructs not to drive yourself
- Requires immediate medical intervention

---

### 3. Never Invents Clinical Information

The service **never**:
- ❌ Suggests specific medications
- ❌ Recommends dosages
- ❌ Diagnoses conditions
- ❌ Claims to treat diseases
- ❌ Invents treatments not in database

**When no recommendations exist**, it:
- ✅ Refers to healthcare professionals
- ✅ Provides severity-based general guidance
- ✅ Includes clear disclaimer
- ✅ Sets `has_recommendations: false`

---

### 4. Condition Not Found Handling

If `condition_id` doesn't exist:
```python
return RecommendationsResponse(
    condition=None,
    recommendations=[],
    self_care=[],
    when_to_see_doctor=[],
    emergency_guidance=[],
    medical_disclaimer=MEDICAL_DISCLAIMER,
    has_recommendations=False,
)
```

**Result**: Empty recommendations with disclaimer, no fabricated data.

---

### 5. Proper Categorization

Recommendations are categorized to help users understand priority:

- **emergency_guidance**: Red-flag symptoms, immediate action needed
- **when_to_see_doctor**: Triggers for medical consultation
- **self_care**: Non-diagnostic supportive care

---

### 6. Database Query Safety

```python
# Only fetch active, approved recommendations
.where(
    Recommendation.is_active == True,
    Recommendation.is_approved == True,  # Optional filter
)
.order_by(Recommendation.priority.asc())
```

**Benefits**:
- Respects `is_active` flag (can disable outdated content)
- Optionally filters by `is_approved` (medical professional review)
- Prioritizes most important guidance first

---

## Example Safety Scenarios

### Scenario 1: Critical Condition, No DB Recommendations

**Input**: Condition with `severity=CRITICAL`, no recommendations in DB

**Output**:
```json
{
  "condition": {
    "id": "...",
    "severity": "critical"
  },
  "emergency_guidance": [
    {
      "title": "Seek Immediate Medical Attention",
      "content": "CRITICAL: This is a medical emergency. Call emergency services (911) immediately..."
    }
  ],
  "has_recommendations": false,
  "medical_disclaimer": "..."
}
```

**Safety**: User is urgently directed to emergency services, not given false reassurance.

---

### Scenario 2: Low Severity, No DB Recommendations

**Input**: Condition with `severity=LOW`, no recommendations in DB

**Output**:
```json
{
  "when_to_see_doctor": [
    {
      "title": "Consult Healthcare Provider",
      "content": "Low severity conditions are typically mild... Specific recommendations for this condition are not yet available. Please consult a healthcare professional..."
    }
  ],
  "has_recommendations": false
}
```

**Safety**: User is advised to seek professional guidance, not given unvalidated self-care advice.

---

### Scenario 3: Invalid Severity Parameter

**Input**: `GET /recommendations/severity/invalid`

**Output**: HTTP 400 Bad Request
```json
{
  "detail": "Invalid severity level. Must be one of: low, moderate, high, critical"
}
```

**Safety**: Clear error message, no default assumptions about severity.

---

## Code Review Checklist

When reviewing or modifying this service, ensure:

- [ ] Medical disclaimer is **always** included in responses
- [ ] Fallback responses **never** invent treatments
- [ ] Emergency severity gets **immediate action** language
- [ ] `has_recommendations: false` when using fallback
- [ ] No specific drug names or dosages are generated
- [ ] Database queries filter for `is_active=True`
- [ ] Severity guidance emphasizes professional care
- [ ] Error responses don't expose internal details

---

## Testing Safety

Unit tests explicitly verify:

```python
def test_medical_disclaimer_inclusion():
    # Every response MUST include disclaimer
    assert MEDICAL_DISCLAIMER in result.medical_disclaimer

def test_no_invented_treatments():
    # When DB is empty, fallback must not invent clinical info
    assert result.has_recommendations is False
    assert "consult" in result.recommendations[0].content.lower()

def test_critical_severity_emergency_emphasis():
    # Critical conditions must get emergency instructions
    assert "911" in result.emergency_guidance[0].content
```

---

## Maintenance Guidelines

### When Adding New Severity Levels

1. Add to `Severity` enum in `models/enums.py`
2. Add guidance to `SEVERITY_GUIDANCE` dict
3. Add test case in `test_severity_guidance_completeness()`
4. Update API documentation

### When Adding New Recommendation Types

1. Add to `RecommendationType` enum
2. Update categorization logic in `get_recommendations_by_condition()`
3. Add corresponding field to `RecommendationsResponse` schema (optional)
4. Add test case for categorization

### Red Flags (Don't Do This!)

```python
# ❌ BAD: Inventing medication advice
"Take aspirin 500mg twice daily"

# ✅ GOOD: Referring to professional
"Consult your healthcare provider about appropriate pain relief options"

# ❌ BAD: Claiming diagnosis
"You have the flu"

# ✅ GOOD: Describing possibility
"Your symptoms may be consistent with influenza. Consult a healthcare provider for proper diagnosis"

# ❌ BAD: Guaranteeing outcome
"This will resolve in 3 days"

# ✅ GOOD: Managing expectations
"Most mild cases improve with rest over several days. Consult a provider if symptoms worsen"
```

---

## Regulatory Considerations

This service is designed for **educational/informational purposes** only. It:

- Does **NOT** provide medical advice
- Does **NOT** diagnose conditions
- Does **NOT** prescribe treatments
- Does **NOT** replace healthcare professionals

**For production deployment** in a clinical context, additional requirements would include:
- FDA registration (if applicable)
- Clinical validation
- Medical professional oversight
- HIPAA compliance
- Adverse event reporting
- Regular content review by licensed professionals

---

## Contact

For questions about safety mechanisms or to report potential issues:
- Review the codebase: `app/application/services/recommendation_service.py`
- Run tests: `pytest tests/unit/test_recommendations.py -v`
- Check documentation: This file

**Remember**: Safety is not a feature—it's a requirement. When in doubt, refer to professional care.
