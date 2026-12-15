// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;
public final class SavedAuditDisclosure {
 private boolean expanded;
 public boolean isExpanded(){return expanded;}
 public void toggle(){expanded=!expanded;}
 public void collapse(){expanded=false;}
 public String label(){return expanded?"Hide saved report details":"Show saved report details";}
 public String body(String report){return expanded?(report==null?"No saved report":report):"Details hidden";}
}
