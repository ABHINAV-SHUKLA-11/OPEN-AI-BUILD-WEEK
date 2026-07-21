# Runbook: Database Connection Pool Exhaustion

## Symptoms
- Services report `ConnectionPoolExhausted` errors
- Database shows `max connections reached (100/100)`
- Request latency spikes dramatically (>5000ms)
- Dependent services begin failing with timeout errors
- CPU usage spikes on database server due to connection queue management

## Severity
- **SEV-1** if payment or core transaction services are affected
- **SEV-2** if only non-critical services are affected

## Diagnosis Steps

1. **Check connection pool stats:**
   ```bash
   kubectl exec -it deployment/database-service -n production -- psql -c "SELECT count(*) FROM pg_stat_activity;"
   ```

2. **Identify connection holders:**
   ```bash
   kubectl exec -it deployment/database-service -n production -- psql -c "SELECT pid, now() - pg_stat_activity.query_start AS duration, query, state FROM pg_stat_activity WHERE state != 'idle' ORDER BY duration DESC LIMIT 20;"
   ```

3. **Check for connection leaks:**
   ```bash
   kubectl logs deployment/payment-service -n production --since=10m | grep -i "connection\|pool\|leak"
   ```

4. **Review recent deployments:**
   ```bash
   kubectl rollout history deployment/payment-service -n production
   ```

## Immediate Fix

### Step 1: Restart affected service pods (releases leaked connections)
```bash
kubectl rollout restart deployment/payment-service -n production
```

### Step 2: Increase connection pool size temporarily
```bash
kubectl set env deployment/payment-service DB_POOL_SIZE=200 -n production
```

### Step 3: Verify recovery
```bash
kubectl logs deployment/payment-service -n production --since=2m | grep -i "pool\|connection"
```

## Rollback
```bash
kubectl rollout undo deployment/payment-service -n production
kubectl set env deployment/payment-service DB_POOL_SIZE=100 -n production
```

## Prevention
1. Implement connection pool monitoring with alerts at 75% utilization
2. Add connection timeout settings (max 30s per connection)
3. Implement connection leak detection in CI/CD pipeline
4. Set up auto-scaling for database connections
5. Add circuit breakers between services and database layer

## Escalation
- If fix doesn't resolve within 15 minutes: escalate to Database Team
- If revenue impact exceeds $10,000: notify VP of Engineering
