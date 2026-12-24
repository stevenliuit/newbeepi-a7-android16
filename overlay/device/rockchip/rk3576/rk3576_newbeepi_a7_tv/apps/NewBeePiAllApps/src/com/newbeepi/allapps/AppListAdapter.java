package com.newbeepi.allapps;

import android.content.Context;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.BaseAdapter;
import android.widget.ImageView;
import android.widget.TextView;

import java.util.ArrayList;
import java.util.List;

public class AppListAdapter extends BaseAdapter {
    private final LayoutInflater mInflater;
    private final List<AppEntry> mEntries = new ArrayList<>();

    public AppListAdapter(Context context) {
        mInflater = LayoutInflater.from(context);
    }

    public void setEntries(List<AppEntry> entries) {
        mEntries.clear();
        mEntries.addAll(entries);
        notifyDataSetChanged();
    }

    @Override
    public int getCount() {
        return mEntries.size();
    }

    @Override
    public AppEntry getItem(int position) {
        return mEntries.get(position);
    }

    @Override
    public long getItemId(int position) {
        return position;
    }

    @Override
    public View getView(int position, View convertView, ViewGroup parent) {
        View view = convertView;
        if (view == null) {
            view = mInflater.inflate(R.layout.item_app, parent, false);
        }
        final AppEntry entry = mEntries.get(position);
        final ImageView icon = view.findViewById(R.id.icon);
        final TextView name = view.findViewById(R.id.name);
        icon.setImageDrawable(entry.icon);
        name.setText(entry.label);
        return view;
    }
}
