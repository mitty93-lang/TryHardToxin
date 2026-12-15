package com.synthicsoft.tryhardtoxin;
class UpdateTriageTest {
 static void test(boolean v){if(!v)throw new AssertionError();}
 public static void main(String[] args){
  String[] labels=UpdateTriage.choices();
  test(labels.length==3);
  test(labels[0].equals(UpdateTriage.CONNECTING.title()));
  test(UpdateTriage.CONNECTING.guidance().contains("does not identify"));
  test(UpdateTriage.DOWNLOAD.guidance().contains("available storage"));
  test(UpdateTriage.NO_UPDATE.guidance().contains("eligibility"));
  labels[0]="edited";test(!UpdateTriage.choices()[0].equals("edited"));
  System.out.println("6 Java update triage checks passed");
 }
}
