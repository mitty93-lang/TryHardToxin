// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;
import java.util.function.BooleanSupplier;
public enum JobRegistration {
 PAUSED("paused in app"), REGISTERED("reported registered; not proof of execution"),
 NOT_REGISTERED("no app job registered"), UNKNOWN("registration unavailable");
 private final String label;
 JobRegistration(String label){this.label=label;}
 public String label(){return label;}
 public static JobRegistration observe(boolean enabled, BooleanSupplier registered){
  if(!enabled)return PAUSED;
  if(registered==null)return UNKNOWN;
  try{return registered.getAsBoolean()?REGISTERED:NOT_REGISTERED;}
  catch(SecurityException e){return UNKNOWN;}
 }
}
