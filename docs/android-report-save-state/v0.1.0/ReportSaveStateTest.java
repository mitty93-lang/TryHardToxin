package com.synthicsoft.tryhardtoxin;
import static com.synthicsoft.tryhardtoxin.ReportSaveState.*;
class ReportSaveStateTest {
 static void need(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){
  int[] calls={0};
  need(attempt(()->{calls[0]++;return true;})==SAVED);
  need(calls[0]==1);
  need(attempt(()->false)==NOT_SAVED);
  need(attempt(()->{throw new SecurityException();})==NOT_SAVED);
  need(attempt(null)==UNKNOWN);
  need(NOT_SAVED.label().contains("may not survive a restart"));
  System.out.println("6 native save-state checks passed");
 }
}
