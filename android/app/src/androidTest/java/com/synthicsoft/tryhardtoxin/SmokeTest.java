package com.synthicsoft.tryhardtoxin;
import android.test.ActivityInstrumentationTestCase2;
public class SmokeTest extends ActivityInstrumentationTestCase2<MainActivity>{
 public SmokeTest(){super(MainActivity.class);}
 public void testLaunch(){assertNotNull(getActivity());assertNotNull(getActivity().getWindow().getDecorView());}
}
