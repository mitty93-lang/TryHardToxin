package com.synthicsoft.tryhardtoxin;
class LockObservationTest {
 static void expect(LockObservation a,String s){if(!a.label().equals(s))throw new AssertionError(a);}
 public static void main(String[] args) {
  expect(LockObservation.read(()->true),"configured");
  expect(LockObservation.read(()->false),"review");
  expect(LockObservation.read(null),"unknown");
  expect(LockObservation.read(()->{throw new SecurityException();}),"unknown");
  System.out.println("4 Java lock-observation checks passed");
 }
}
