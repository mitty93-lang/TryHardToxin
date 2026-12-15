package com.synthicsoft.tryhardtoxin;
import static com.synthicsoft.tryhardtoxin.SettingsAccessOutcome.*;
class SettingsAccessOutcomeTest {
 static void need(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){
  need(of(false,false)==SETTINGS_MISSING);
  need(of(false,true)==SETTINGS_DENIED);
  need(of(true,false)==STORE_MISSING);
  need(of(true,true)==STORE_DENIED);
  need(SETTINGS_DENIED.notice().contains("No alternate route")&&STORE_DENIED.notice().contains("No alternate route"));
  System.out.println("5 native access outcome checks passed");
 }
}
