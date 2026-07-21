# Runbook: High CPU Usage

## Symptoms
- CPU usage exceeds 80% on one or more services
- Response latency increases
- Potential request timeouts

## Diagnosis Steps
1. Identify the service with high CPU: `kubectl top pods -n production`
2. Check for runaway processes: `kubectl exec -it <pod> -- top -b -n 1`
3. Review recent deployments or config changes
4. Check for traffic spikes in metrics dashboard

## Immediate Fix
1. Scale up the affected deployment:
   ```bash
   kubectl scale deployment/<service> --replicas=5 -n production
   ```
2. If caused by a bad deploy, rollback:
   ```bash
   kubectl rollout undo deployment/<service> -n production
   ```

## Escalation
- If CPU stays above 90% after scaling: escalate to Platform Team
