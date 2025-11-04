from pydantic import BaseSettings, Field
from typing import List


class Settings(BaseSettings):
    kafka_bootstrap_servers: str = Field("localhost:9092", env="KAFKA_BOOTSTRAP_SERVERS")
    kafka_topic: str = Field("transactions_raw", env="KAFKA_TOPIC")
    api_keys_csv: str = Field("dev_key_123", env="API_KEYS")
    service_host: str = Field("0.0.0.0", env="SERVICE_HOST")
    service_port: int = Field(8080, env="SERVICE_PORT")

    @property
    def api_keys(self) -> List[str]:
        return [k.strip() for k in self.api_keys_csv.split(",") if k.strip()]

    class Config:
        env_file = ".env"
        case_sensitive = False


