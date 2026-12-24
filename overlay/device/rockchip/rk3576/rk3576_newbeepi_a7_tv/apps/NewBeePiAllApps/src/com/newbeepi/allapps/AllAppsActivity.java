package com.newbeepi.allapps;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.graphics.drawable.Drawable;
import android.os.Bundle;
import android.text.TextUtils;
import android.view.View;
import android.widget.AdapterView;
import android.widget.GridView;
import android.widget.TextView;

import java.text.Collator;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/**
 * NewBeePi "全部应用" (All Apps) TV helper.
 *
 * Google TV's launcher only lists apps that declare CATEGORY_LEANBACK_LAUNCHER, so
 * phone/tablet-style apps (and third-party launchers) are invisible there. This app
 * collects both LEANBACK_LAUNCHER and plain LAUNCHER activities and shows them in a
 * D-pad friendly grid.
 */
public class AllAppsActivity extends Activity {
    private GridView mGrid;
    private TextView mSubtitle;
    private TextView mEmpty;
    private AppListAdapter mAdapter;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_all_apps);

        mGrid = findViewById(R.id.grid);
        mSubtitle = findViewById(R.id.subtitle);
        mEmpty = findViewById(R.id.empty);

        mAdapter = new AppListAdapter(this);
        mGrid.setAdapter(mAdapter);
        mGrid.setOnItemClickListener(new AdapterView.OnItemClickListener() {
            @Override
            public void onItemClick(AdapterView<?> parent, View view, int position, long id) {
                launch(mAdapter.getItem(position));
            }
        });
    }

    @Override
    protected void onResume() {
        super.onResume();
        loadApps();
    }

    private void loadApps() {
        final PackageManager pm = getPackageManager();
        final List<ResolveInfo> resolved = new ArrayList<>();
        final Set<String> seen = new HashSet<>();

        final String[] categories = {
                Intent.CATEGORY_LEANBACK_LAUNCHER,
                Intent.CATEGORY_LAUNCHER,
        };
        for (String category : categories) {
            final Intent intent = new Intent(Intent.ACTION_MAIN).addCategory(category);
            final List<ResolveInfo> list = pm.queryIntentActivities(intent, 0);
            if (list == null) {
                continue;
            }
            for (ResolveInfo ri : list) {
                if (ri.activityInfo == null) {
                    continue;
                }
                if (getPackageName().equals(ri.activityInfo.packageName)) {
                    continue;
                }
                final String key = ri.activityInfo.packageName + "/" + ri.activityInfo.name;
                if (seen.add(key)) {
                    resolved.add(ri);
                }
            }
        }

        final List<AppEntry> entries = new ArrayList<>();
        for (ResolveInfo ri : resolved) {
            CharSequence labelSeq = ri.loadLabel(pm);
            String label = labelSeq != null ? labelSeq.toString().trim() : "";
            if (TextUtils.isEmpty(label)) {
                label = ri.activityInfo.packageName;
            }
            Drawable icon = ri.loadIcon(pm);
            entries.add(new AppEntry(label, ri.activityInfo.packageName,
                    ri.activityInfo.name, icon));
        }

        final Collator collator = Collator.getInstance(Locale.getDefault());
        Collections.sort(entries, new Comparator<AppEntry>() {
            @Override
            public int compare(AppEntry a, AppEntry b) {
                int c = collator.compare(a.label, b.label);
                if (c != 0) {
                    return c;
                }
                return a.packageName.compareTo(b.packageName);
            }
        });

        mAdapter.setEntries(entries);
        mSubtitle.setText(getString(R.string.subtitle, entries.size()));

        final boolean empty = entries.isEmpty();
        mEmpty.setVisibility(empty ? View.VISIBLE : View.GONE);
        mGrid.setVisibility(empty ? View.GONE : View.VISIBLE);
        if (!empty) {
            mGrid.setSelection(0);
            mGrid.requestFocus();
        }
    }

    private void launch(AppEntry entry) {
        if (entry == null) {
            return;
        }
        final Intent intent = new Intent(Intent.ACTION_MAIN);
        intent.setClassName(entry.packageName, entry.activityName);
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK
                | Intent.FLAG_ACTIVITY_RESET_TASK_IF_NEEDED);
        try {
            startActivity(intent);
        } catch (ActivityNotFoundException e) {
            final Intent fallback = getPackageManager().getLaunchIntentForPackage(entry.packageName);
            if (fallback != null) {
                fallback.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                try {
                    startActivity(fallback);
                } catch (ActivityNotFoundException ignored) {
                    // nothing else we can do
                }
            }
        }
    }
}
