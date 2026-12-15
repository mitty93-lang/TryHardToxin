// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;
import java.util.function.BooleanSupplier;

public enum ReportSaveState {
 UNKNOWN("No save verified by this app process"),
 SAVED("Last local report save succeeded"),
 NOT_SAVED("Last report save could not be confirmed; displayed data may not survive a restart");
 private final String label;
 ReportSaveState(String label){this.label=label;}
 public String label(){return label;}
 public static ReportSaveState attempt(BooleanSupplier save){
  if(save==null)return UNKNOWN;
  try{return save.getAsBoolean()?SAVED:NOT_SAVED;}
  catch(RuntimeException e){return NOT_SAVED;}
 }
}
