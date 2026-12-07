FROM python:3.12-alpine

LABEL org.opencontainers.image.source="https://github.com/pjrpjr/bazaar-people"
LABEL org.opencontainers.image.description="Verified-only B2B people enrichment router, ArchiveCache (100%/10%), and buying-trigger outcome MCP server"
LABEL org.opencontainers.image.licenses="MIT"
LABEL io.modelcontextprotocol.server.name="io.github.pjrpjr/bazaar-people"

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY bazaar_people ./bazaar_people

RUN pip install --no-cache-dir --no-deps .

ENTRYPOINT ["bazaar-people-mcp"]
