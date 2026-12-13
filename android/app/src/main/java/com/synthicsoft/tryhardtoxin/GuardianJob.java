package com.synthicsoft.tryhardtoxin;
import android.app.job.*;
public final class GuardianJob extends JobService {
 @Override public boolean onStartJob(JobParameters p){Guardian.cycle(this);return false;}
 @Override public boolean onStopJob(JobParameters p){return false;}
}
