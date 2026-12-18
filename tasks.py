
from .celery_app import celery

from .ingestion import ingest_documents


@celery.task(bind=True)
def process_ingestion(self, paths):

    try:

        self.update_state(
            state="PROGRESS",
            meta={"message": "Ingestion started"}
        )

        result = ingest_documents(paths)

        return {
            "status": "completed",
            "message": "Ingestion completed successfully",
            **result
        }

    except Exception as error:

        raise error
