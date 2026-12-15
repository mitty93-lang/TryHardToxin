// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import androidx.lifecycle.Lifecycle;
import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

@RunWith(AndroidJUnit4.class)
public class DisclosureInstrumentationTest {
 private static Button find(View view,String label){
  if(view instanceof Button && label.contentEquals(((Button)view).getText()))return (Button)view;
  if(view instanceof ViewGroup){
   ViewGroup group=(ViewGroup)view;
   for(int i=0;i<group.getChildCount();i++){
    Button found=find(group.getChildAt(i),label);
    if(found!=null)return found;
   }
  }
  return null;
 }
 @Test public void detailsRequireTapAndCollapseAfterPause(){
  try(ActivityScenario<MainActivity> scene=ActivityScenario.launch(MainActivity.class)){
   scene.onActivity(a->{
    View root=a.getWindow().getDecorView();
    Button reveal=find(root,"Show saved report details");
    assertNotNull(reveal);
    assertNull(find(root,"Hide saved report details"));
    assertTrue(reveal.performClick());
    assertNotNull(find(root,"Hide saved report details"));
   });
   // STARTED on the downward transition exercises onPause without requiring onStop.
   scene.moveToState(Lifecycle.State.STARTED);
   assertEquals(Lifecycle.State.STARTED,scene.getState());
   scene.moveToState(Lifecycle.State.RESUMED);
   scene.onActivity(a->{
    View root=a.getWindow().getDecorView();
    assertNotNull(find(root,"Show saved report details"));
    assertNull(find(root,"Hide saved report details"));
   });
  }
 }
}
