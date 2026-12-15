package com.synthicsoft.tryhardtoxin;
import java.time.LocalDate;

public class PatchDateReviewTest {
 private static final LocalDate REF=LocalDate.parse("2026-12-05"), DAY=LocalDate.parse("2026-12-15");
 private static void expect(String input,String wanted) {
  String got=PatchDateReview.describe(input,REF,DAY);
  if(!got.equals(wanted))throw new AssertionError(got);
 }
 public static void main(String[] args){
  expect("2026-12-04","Review: reported patch date is older than reference 2026-12-05");
  expect("2026-12-05","Reported patch date meets reference 2026-12-05");
  expect("2026-12-15","Reported patch date meets reference 2026-12-05");
  expect("2026-12-16","Review: reported patch date is after device date 2026-12-15");
  expect("2026-02-30","Unknown reported patch date");
  expect(null,"Unknown reported patch date");
  expect("","Unknown reported patch date");
  System.out.println("7 native Java patch-date checks passed");
 }
}
