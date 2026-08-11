from pydantic import BaseModel, ConfigDict, Field


class FcmDatabaseConnectionCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    database_type: str = Field(default="POSTGRESQL", pattern="^(POSTGRESQL|MSSQL|ORACLE)$")
    db_url: str = Field(min_length=10, max_length=1000)
    username: str = Field(min_length=1, max_length=255)
    password: str = Field(min_length=1, max_length=500)
    source_table: str = Field(default="FCM_SLA_ALERT_EXPORT", pattern=r"^[A-Za-z0-9_.$]+$")
    enabled: bool = True


class FcmDatabaseConnectionUpdate(BaseModel):
    database_type: str | None = Field(default=None, pattern="^(POSTGRESQL|MSSQL|ORACLE)$")
    db_url: str | None = Field(default=None, min_length=10, max_length=1000)
    username: str | None = Field(default=None, min_length=1, max_length=255)
    password: str | None = Field(default=None, min_length=1, max_length=500)
    source_table: str | None = Field(default=None, pattern=r"^[A-Za-z0-9_.$]+$")
    enabled: bool | None = None


class FcmDatabaseConnectionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    database_type: str
    db_url: str
    username: str
    source_table: str
    enabled: bool
    password_configured: bool = True
