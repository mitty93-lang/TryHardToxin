package com.synthicsoft.tryhardtoxin;
import static com.synthicsoft.tryhardtoxin.JobRegistration.*;
class JobRegistrationTest {
 static void need(boolean v){if(!v)throw new AssertionError();}
 public static void main(String[] args){
  need(observe(false,()->{throw new AssertionError("paused fetched scheduler");})==PAUSED);
  need(observe(true,()->true)==REGISTERED);
  need(observe(true,()->false)==NOT_REGISTERED);
  need(observe(true,null)==UNKNOWN);
  need(observe(true,()->{throw new SecurityException();})==UNKNOWN);
  need(REGISTERED.label().contains("not proof of execution"));
  System.out.println("6 native job-registration checks passed");
 }
}
