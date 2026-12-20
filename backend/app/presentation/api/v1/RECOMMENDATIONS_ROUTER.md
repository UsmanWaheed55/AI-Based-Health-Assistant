# Recommendations Router Registration

## Status: Standalone (Not Yet Registered)

This router is implemented as a **standalone module** to avoid merge conflicts with pending PRs (`feature/symptom-analysis` and `feature/ml-prediction`).

## To Register This Router

After the pending PRs are merged, add this line to `app/presentation/api/router.py`:

```python
from app.presentation.api.v1 import auth, health, recommendations, users

# ...

router.include_router(recommendations.router)
```

## Endpoints Provided

- `GET /api/v1/recommendations/condition/{condition_id}` - Get recommendations for a specific condition
- `GET /api/v1/recommendations/severity/{severity}` - Get recommendations by severity level

Both endpoints require JWT authentication.

## Testing Without Router Registration

You can test the service layer directly:

```python
from app.application.services.recommendation_service import RecommendationService
from app.repositories.implementations.recommendation_repository import RecommendationRepository

# In your test or integration code:
service = RecommendationService(
    recommendation_repo=RecommendationRepository(db_session),
    db_session=db_session
)

result = await service.get_recommendations_by_condition(condition_id)
```

## Integration After Merge

Once registered in the main router, the recommendations endpoints will be available at:
- http://localhost:8000/api/v1/recommendations/condition/{uuid}
- http://localhost:8000/api/v1/recommendations/severity/{low|moderate|high|critical}
