// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;
import java.util.function.BooleanSupplier;
public enum LockObservation {
 CONFIGURED("configured"), REVIEW("review"), UNKNOWN("unknown");
 private final String label;
 LockObservation(String label){this.label=label;}
 public String label(){return label;}
 public static LockObservation read(BooleanSupplier platform) {
  if(platform==null) return UNKNOWN;
  try { return platform.getAsBoolean()?CONFIGURED:REVIEW; }
  catch(SecurityException e){return UNKNOWN;}
 }
}
