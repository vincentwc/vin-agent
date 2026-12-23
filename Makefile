COMPOSE_FILE := deploy/docker-compose.yaml
ENV_FILE := .env
COMPOSE := docker compose -f $(COMPOSE_FILE) --env-file $(ENV_FILE)

.PHONY: infra-up infra-down infra-ps infra-logs infra-config infra-shell-db infra-shell-redis infra-check infra-clean

infra-up:
	@test -f $(ENV_FILE) || { echo "Missing $(ENV_FILE). Run: cp .env.example .env, then set POSTGRES_PASSWORD."; exit 1; }
	$(COMPOSE) up -d --wait

infra-down:
	$(COMPOSE) down

infra-ps:
	$(COMPOSE) ps

infra-logs:
	$(COMPOSE) logs -f --tail=100

infra-config:
	$(COMPOSE) config

infra-shell-db:
	$(COMPOSE) exec postgres psql -U vin_agent -d vin_agent

infra-shell-redis:
	$(COMPOSE) exec redis redis-cli

infra-check:
	$(COMPOSE) ps
	$(COMPOSE) exec postgres psql -U vin_agent -d vin_agent -tAc "SELECT extversion FROM pg_extension WHERE extname = 'vector';"
	$(COMPOSE) exec redis redis-cli PING

infra-clean:
	$(COMPOSE) down -v
