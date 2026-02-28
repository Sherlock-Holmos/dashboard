package com.audit.etl.service;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicLong;

import org.springframework.stereotype.Service;

import com.audit.etl.model.EtlJob;
import com.audit.etl.model.EtlStatus;

@Service
public class EtlStatusService {
    private final AtomicLong processed = new AtomicLong(12800);
    private final AtomicLong errors = new AtomicLong(6);
    private LocalDateTime lastRun = LocalDateTime.now().minusMinutes(18);
    private LocalDateTime nextRun = LocalDateTime.now().plusMinutes(12);

    private final List<EtlJob> jobs = new ArrayList<>();

    public EtlStatusService() {
        jobs.add(new EtlJob("job-collect", "数据采集", "ready", lastRun.minusMinutes(40), 5200L));
        jobs.add(new EtlJob("job-clean", "数据清洗", "ready", lastRun.minusMinutes(30), 3400L));
        jobs.add(new EtlJob("job-feature", "特征加工", "ready", lastRun.minusMinutes(20), 2800L));
        jobs.add(new EtlJob("job-export", "入仓同步", "ready", lastRun.minusMinutes(10), 2100L));
    }

    public EtlStatus getStatus() {
        return new EtlStatus("idle", lastRun, nextRun, processed.get(), errors.get());
    }

    public List<EtlJob> listJobs() {
        return jobs;
    }

    public EtlJob triggerJob(String jobId) {
        EtlJob target = jobs.stream().filter(job -> job.getId().equals(jobId)).findFirst().orElse(null);
        if (target == null && !jobs.isEmpty()) {
            target = jobs.get(0);
        }
        if (target != null) {
            target.setStatus("running");
            target.setLastRun(LocalDateTime.now());
            target.setDurationMs(1800L);
            processed.addAndGet(420);
            lastRun = target.getLastRun();
            nextRun = lastRun.plusMinutes(15);
            target.setStatus("ready");
        }
        return target;
    }
}
