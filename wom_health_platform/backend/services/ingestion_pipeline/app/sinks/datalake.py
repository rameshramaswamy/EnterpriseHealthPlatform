import threading
import queue
import logging
import time
from backend.services.ingestion_pipeline.app.sinks.datalake import S3BatchSink # Import the previous batch logic

logger = logging.getLogger("async_sink")

class AsyncS3Sink:
    def __init__(self, queue_size=10000):
        self.internal_queue = queue.Queue(maxsize=queue_size)
        self.s3_batch_sink = S3BatchSink()
        self.running = True
        
        # Start Background Worker Thread
        self.worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
        self.worker_thread.start()

    def add(self, data: dict):
        """
        Non-blocking add. If queue is full, it blocks (backpressure mechanism).
        """
        try:
            self.internal_queue.put(data, block=True, timeout=5.0)
        except queue.Full:
            logger.error("Internal Memory Queue Full! S3 is too slow. Dropping message.")
            # In real Enterprise, you might fallback to local disk here.

    def _worker_loop(self):
        """
        Background thread that moves data from Queue -> S3BatchSink
        """
        logger.info("🧵 Background Upload Thread Started")
        while self.running or not self.internal_queue.empty():
            try:
                # Get data with timeout to allow checking self.running periodically
                data = self.internal_queue.get(timeout=1.0)
                
                # Add to the Batch Sink (which handles buffering logic internally)
                self.s3_batch_sink.add(data)
                
                self.internal_queue.task_done()
            except queue.Empty:
                # No data? Force flush the batch sink to respect time limits
                self.s3_batch_sink.flush_if_needed() # (Requires adding this public method to S3BatchSink)
                continue
            except Exception as e:
                logger.error(f"Worker Error: {e}")

    def close(self):
        logger.info("Stopping Async Sink...")
        self.running = False
        self.worker_thread.join()
        self.s3_batch_sink.close()