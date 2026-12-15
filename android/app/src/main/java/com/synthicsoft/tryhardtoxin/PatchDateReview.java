// SPDX-License-Identifier: MIT
// Adam Joseph Rivers, CEO and Founder, Synthicsoft Labs LLC
package com.synthicsoft.tryhardtoxin;

import java.time.LocalDate;
import java.time.format.DateTimeParseException;

public final class PatchDateReview {
 private PatchDateReview() {}
 public static String describe(String reported, LocalDate reference, LocalDate deviceDay) {
  if (reported == null || !reported.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")) {
   return "Unknown reported patch date";
  }
  final LocalDate date;
  try { date = LocalDate.parse(reported); }
  catch (DateTimeParseException ex) { return "Unknown reported patch date"; }
  if (date.isAfter(deviceDay)) {
   return "Review: reported patch date is after device date " + deviceDay;
  }
  if (date.isBefore(reference)) {
   return "Review: reported patch date is older than reference " + reference;
  }
  return "Reported patch date meets reference " + reference;
 }
}
