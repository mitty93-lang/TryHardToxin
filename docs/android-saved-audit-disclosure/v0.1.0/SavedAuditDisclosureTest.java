package com.synthicsoft.tryhardtoxin;
class SavedAuditDisclosureTest {
 static void need(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){
  SavedAuditDisclosure r=new SavedAuditDisclosure();
  need(!r.isExpanded()&&r.body("private text").equals("Details hidden"));
  need(r.label().equals("Show saved report details"));
  r.toggle();need(r.isExpanded()&&r.body("private text").equals("private text"));
  need(r.label().equals("Hide saved report details"));
  r.collapse();need(!r.isExpanded()&&!r.body("private text").contains("private"));
  r.toggle();need(r.body(null).equals("No saved report"));
  System.out.println("6 native saved-audit disclosure checks passed");
 }
}
