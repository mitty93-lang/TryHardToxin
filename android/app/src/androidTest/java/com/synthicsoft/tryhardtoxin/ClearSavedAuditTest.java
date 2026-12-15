// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;

import android.app.AlertDialog;
import android.content.DialogInterface;
import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.atomic.AtomicReference;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

@RunWith(AndroidJUnit4.class)
public class ClearSavedAuditTest {
 @Test public void cancellationRetainsReportAndDeletionChangesOnlyReportKey(){
  AtomicReference<Map<String,Object>> expectedAfterDeletion=new AtomicReference<>();
  try(ActivityScenario<MainActivity> scene=ActivityScenario.launch(MainActivity.class)){
   scene.onActivity(a->{
    assertTrue(Guardian.prefs(a).edit().putString("last","isolated test report").commit());
    Map<String,Object> before=new HashMap<>(Guardian.prefs(a).getAll());
    before.remove("last");
    expectedAfterDeletion.set(before);
    AlertDialog dialog=a.showDeleteSavedAuditDialog();
    assertTrue(dialog.getButton(DialogInterface.BUTTON_NEGATIVE).performClick());
   });
   InstrumentationRegistry.getInstrumentation().waitForIdleSync();
   scene.onActivity(a->{
    assertEquals("isolated test report",Guardian.latest(a));
    AlertDialog dialog=a.showDeleteSavedAuditDialog();
    assertTrue(dialog.getButton(DialogInterface.BUTTON_POSITIVE).performClick());
   });
   InstrumentationRegistry.getInstrumentation().waitForIdleSync();
   scene.onActivity(a->{
    assertFalse(Guardian.prefs(a).contains("last"));
    assertEquals(expectedAfterDeletion.get(),Guardian.prefs(a).getAll());
    assertEquals("No saved report",Guardian.latest(a));
   });
  }
 }
}
