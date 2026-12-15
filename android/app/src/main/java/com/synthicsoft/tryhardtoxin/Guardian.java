package com.synthicsoft.tryhardtoxin;
import android.app.admin.*;
import android.app.job.*;
import android.content.*;
import android.os.*;
import java.util.List;

/** Local, user-visible periodic security maintenance; no network, no privilege acquisition. */
public final class Guardian {
 static final int JOB=42003;
 private static volatile ReportSaveState reportSave=ReportSaveState.UNKNOWN;
 static String reportSaveLabel(){return reportSave.label();}
 static SharedPreferences prefs(Context c){return c.getSharedPreferences("guardian",Context.MODE_PRIVATE);}
 static boolean enabled(Context c){return prefs(c).getBoolean("enabled",true);}
 static String latest(Context c){return prefs(c).getString("last","No saved report");}
 static synchronized boolean deleteSavedAudit(Context c){
  try {
   if(!prefs(c).edit().remove("last").commit())return false;
   reportSave=ReportSaveState.UNKNOWN;
   return true;
  } catch(RuntimeException unavailable){return false;}
 }
 static String registrationLabel(Context c){
  JobScheduler scheduler=c.getSystemService(JobScheduler.class);
  return JobRegistration.observe(enabled(c),scheduler==null?null:()->scheduler.getPendingJob(JOB)!=null).label();
 }
 static void schedule(Context c){
  JobScheduler s=c.getSystemService(JobScheduler.class);
  if(s!=null&&enabled(c)&&s.getPendingJob(JOB)==null){
   int status=s.schedule(new JobInfo.Builder(JOB,new ComponentName(c,GuardianJob.class)).setPeriodic(60*60*1000L).setPersisted(true).build());
   prefs(c).edit().putBoolean("scheduled",status==JobScheduler.RESULT_SUCCESS).apply();
  }
 }
 static synchronized String cycle(Context c){
  SharedPreferences p=prefs(c); DevicePolicyManager d=c.getSystemService(DevicePolicyManager.class);
  UserManager u=c.getSystemService(UserManager.class); ComponentName admin=new ComponentName(c,Admin.class);
  List<String> result=PolicyEngine.run(new PolicyEngine.Adapter(){
   public boolean owner(){return d!=null&&d.isDeviceOwnerApp(c.getPackageName());}
   public boolean enabled(){return Guardian.enabled(c);}
   public boolean supports(String rule){return !rule.equals("no_install_unknown_sources_globally")||Build.VERSION.SDK_INT>=29;}
   public boolean ownRestriction(String rule){return d.getUserRestrictions(admin).getBoolean(rule);}
   public boolean effectiveRestriction(String rule){return u!=null&&u.hasUserRestriction(rule);}
   public void addRestriction(String rule){d.addUserRestriction(admin,rule);}
   public boolean journal(String key){return p.edit().putBoolean("applied:"+key,true).commit();}
   public int otaType(){SystemUpdatePolicy pol=d.getSystemUpdatePolicy();return pol==null?0:pol.getPolicyType();}
   public void automaticOta(){d.setSystemUpdatePolicy(admin,SystemUpdatePolicy.createAutomaticInstallPolicy());}
   public boolean hasFreezePeriods(){SystemUpdatePolicy pol=d.getSystemUpdatePolicy();return Build.VERSION.SDK_INT>=28&&pol!=null&&!pol.getFreezePeriods().isEmpty();}
  });
  String summary=java.time.Instant.now()+"\n"+String.join("\n",result)+"\nReported patch: "+Build.VERSION.SECURITY_PATCH+"\nOEM firmware availability, app updates and hardware integrity remain separate from policy verification.";
  reportSave=ReportSaveState.attempt(()->p.edit().putString("last",summary).commit());
  return summary;
 }
 static synchronized String pause(Context c){
  SharedPreferences p=prefs(c); if(!p.edit().putBoolean("enabled",false).commit())return "Pause could not be recorded";
  JobScheduler s=c.getSystemService(JobScheduler.class);if(s!=null)s.cancel(JOB);
  // Deliberately leave stronger protections in place; authorized administrator can change policies.
  return "Periodic maintenance paused. Existing security policies remain in effect.";
 }
 static void resume(Context c){if(prefs(c).edit().putBoolean("enabled",true).commit())schedule(c);}
}
