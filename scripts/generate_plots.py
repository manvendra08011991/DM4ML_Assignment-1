"""
Data Preparation & EDA - Plot Generation Script
Generates summary plots (histograms, heatmaps) for data analysis
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import sys
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data.validate import load_raw_data, validate_all
from src.transform.features import build_basic_features, build_interaction_matrix

# Set style
sns.set_style('whitegrid')
plt.rcParams['figure.figsize'] = (14, 6)
plt.rcParams['font.size'] = 10


def ensure_plot_dir():
    """Create plots directory if it doesn't exist"""
    plot_dir = Path('plots')
    plot_dir.mkdir(parents=True, exist_ok=True)
    logger.info(f"Plot directory ready: {plot_dir.absolute()}")
    return plot_dir


def plot_event_type_distribution(interactions):
    """Generate event type distribution plots"""
    logger.info("Generating event type distribution plots...")

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Histogram: Event type distribution
    event_counts = interactions['event_type'].value_counts()
    axes[0].bar(event_counts.index, event_counts.values, color='steelblue', edgecolor='black', alpha=0.7)
    axes[0].set_xlabel('Event Type', fontsize=12, fontweight='bold')
    axes[0].set_ylabel('Count', fontsize=12, fontweight='bold')
    axes[0].set_title('Distribution of Event Types', fontsize=13, fontweight='bold')
    axes[0].grid(axis='y', alpha=0.3)
    for i, v in enumerate(event_counts.values):
        axes[0].text(i, v + 10, str(v), ha='center', fontweight='bold')

    # Pie chart: Event type proportion
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
    axes[1].pie(event_counts.values, labels=event_counts.index, autopct='%1.1f%%',
                colors=colors, startangle=90)
    axes[1].set_title('Event Type Proportions', fontsize=13, fontweight='bold')

    plt.tight_layout()
    plt.savefig('plots/01_event_type_distribution.png', dpi=300, bbox_inches='tight')
    plt.close()
    logger.info("✓ Saved: plots/01_event_type_distribution.png")


def plot_rating_distribution(interactions):
    """Generate rating distribution plots"""
    logger.info("Generating rating distribution plots...")

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Histogram: Rating distribution
    ratings = interactions[interactions['rating'].notna()]['rating']
    axes[0].hist(ratings, bins=20, color='coral', edgecolor='black', alpha=0.7)
    axes[0].set_xlabel('Rating Value', fontsize=12, fontweight='bold')
    axes[0].set_ylabel('Frequency', fontsize=12, fontweight='bold')
    axes[0].set_title('Distribution of Ratings', fontsize=13, fontweight='bold')
    axes[0].grid(axis='y', alpha=0.3)

    # Rating box plot
    rating_events = interactions[interactions['rating'].notna()].copy()
    axes[1].boxplot([rating_events['rating'].values], labels=['Ratings'])
    axes[1].set_ylabel('Rating Value', fontsize=12, fontweight='bold')
    axes[1].set_title('Rating Box Plot', fontsize=13, fontweight='bold')
    axes[1].grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.savefig('plots/02_rating_distribution.png', dpi=300, bbox_inches='tight')
    plt.close()
    logger.info("✓ Saved: plots/02_rating_distribution.png")


def plot_item_popularity(interactions, items):
    """Generate item popularity analysis plots"""
    logger.info("Generating item popularity plots...")

    # Item popularity
    item_popularity = interactions.groupby('item_id').size().reset_index(name='interaction_count')
    item_popularity = item_popularity.merge(items[['item_id', 'title', 'category']], on='item_id')

    fig, axes = plt.subplots(2, 2, figsize=(15, 10))

    # Histogram: Item popularity distribution
    axes[0, 0].hist(item_popularity['interaction_count'], bins=30, color='seagreen', edgecolor='black', alpha=0.7)
    axes[0, 0].set_xlabel('Number of Interactions', fontsize=11, fontweight='bold')
    axes[0, 0].set_ylabel('Number of Items', fontsize=11, fontweight='bold')
    axes[0, 0].set_title('Item Popularity Distribution', fontsize=12, fontweight='bold')
    axes[0, 0].grid(axis='y', alpha=0.3)

    # Top 10 most popular items
    top_items = item_popularity.nlargest(10, 'interaction_count')
    axes[0, 1].barh(range(len(top_items)), top_items['interaction_count'].values, color='teal', alpha=0.7, edgecolor='black')
    axes[0, 1].set_yticks(range(len(top_items)))
    axes[0, 1].set_yticklabels([f"{t[:20]}..." if len(t) > 20 else t for t in top_items['title'].values], fontsize=9)
    axes[0, 1].set_xlabel('Interaction Count', fontsize=11, fontweight='bold')
    axes[0, 1].set_title('Top 10 Most Popular Items', fontsize=12, fontweight='bold')
    axes[0, 1].grid(axis='x', alpha=0.3)

    # Popularity by category
    category_popularity = interactions.merge(items[['item_id', 'category']], on='item_id').groupby('category').size().reset_index(name='count')
    axes[1, 0].bar(category_popularity['category'], category_popularity['count'], color='mediumpurple', alpha=0.7, edgecolor='black')
    axes[1, 0].set_xlabel('Category', fontsize=11, fontweight='bold')
    axes[1, 0].set_ylabel('Interaction Count', fontsize=11, fontweight='bold')
    axes[1, 0].set_title('Interactions by Category', fontsize=12, fontweight='bold')
    axes[1, 0].tick_params(axis='x', rotation=45)
    axes[1, 0].grid(axis='y', alpha=0.3)

    # Cumulative distribution (Pareto)
    sorted_popularity = item_popularity['interaction_count'].sort_values(ascending=False).reset_index(drop=True)
    cumulative = sorted_popularity.cumsum() / sorted_popularity.sum()
    axes[1, 1].plot(cumulative.index, cumulative.values, linewidth=2.5, color='darkred')
    axes[1, 1].fill_between(cumulative.index, cumulative.values, alpha=0.3, color='darkred')
    axes[1, 1].axhline(y=0.8, color='green', linestyle='--', linewidth=2, label='80% threshold')
    axes[1, 1].set_xlabel('Item Rank', fontsize=11, fontweight='bold')
    axes[1, 1].set_ylabel('Cumulative Interaction %', fontsize=11, fontweight='bold')
    axes[1, 1].set_title('Cumulative Popularity (Pareto)', fontsize=12, fontweight='bold')
    axes[1, 1].legend(fontsize=10)
    axes[1, 1].grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig('plots/03_item_popularity.png', dpi=300, bbox_inches='tight')
    plt.close()
    logger.info("✓ Saved: plots/03_item_popularity.png")


def plot_user_activity(interactions):
    """Generate user activity analysis plots"""
    logger.info("Generating user activity plots...")

    # User activity
    user_activity = interactions.groupby('user_id').size().reset_index(name='interaction_count')

    fig, axes = plt.subplots(2, 2, figsize=(15, 10))

    # Histogram: User activity distribution
    axes[0, 0].hist(user_activity['interaction_count'], bins=30, color='skyblue', edgecolor='black', alpha=0.7)
    axes[0, 0].set_xlabel('Number of Interactions', fontsize=11, fontweight='bold')
    axes[0, 0].set_ylabel('Number of Users', fontsize=11, fontweight='bold')
    axes[0, 0].set_title('User Activity Distribution', fontsize=12, fontweight='bold')
    axes[0, 0].grid(axis='y', alpha=0.3)

    # User activity by percentile
    percentiles = [10, 25, 50, 75, 90, 95, 99]
    perc_values = [np.percentile(user_activity['interaction_count'], p) for p in percentiles]
    axes[0, 1].bar(range(len(percentiles)), perc_values, color='lightcoral', alpha=0.7, edgecolor='black')
    axes[0, 1].set_xticks(range(len(percentiles)))
    axes[0, 1].set_xticklabels([f"P{p}" for p in percentiles])
    axes[0, 1].set_ylabel('Interaction Count', fontsize=11, fontweight='bold')
    axes[0, 1].set_title('User Activity by Percentile', fontsize=12, fontweight='bold')
    axes[0, 1].grid(axis='y', alpha=0.3)
    for i, v in enumerate(perc_values):
        axes[0, 1].text(i, v + 0.5, f'{int(v)}', ha='center', fontsize=9)

    # Active users breakdown
    active_threshold = [1, 5, 10, 20]
    active_counts = [len(user_activity[user_activity['interaction_count'] >= t]) for t in active_threshold]
    axes[1, 0].plot(active_threshold, active_counts, marker='o', linewidth=2.5, markersize=10, color='darkgreen')
    axes[1, 0].set_xlabel('Minimum Interactions Threshold', fontsize=11, fontweight='bold')
    axes[1, 0].set_ylabel('Number of Users', fontsize=11, fontweight='bold')
    axes[1, 0].set_title('Active Users by Threshold', fontsize=12, fontweight='bold')
    axes[1, 0].grid(alpha=0.3)

    # User activity cumulative distribution (Pareto)
    sorted_activity = user_activity['interaction_count'].sort_values(ascending=False).reset_index(drop=True)
    cumulative = sorted_activity.cumsum() / sorted_activity.sum()
    axes[1, 1].plot(cumulative.index, cumulative.values, linewidth=2.5, color='darkblue')
    axes[1, 1].fill_between(cumulative.index, cumulative.values, alpha=0.3, color='darkblue')
    axes[1, 1].axhline(y=0.8, color='red', linestyle='--', linewidth=2, label='80% threshold')
    axes[1, 1].set_xlabel('User Rank', fontsize=11, fontweight='bold')
    axes[1, 1].set_ylabel('Cumulative Interaction %', fontsize=11, fontweight='bold')
    axes[1, 1].set_title('Cumulative User Activity (Pareto)', fontsize=12, fontweight='bold')
    axes[1, 1].legend(fontsize=10)
    axes[1, 1].grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig('plots/04_user_activity.png', dpi=300, bbox_inches='tight')
    plt.close()
    logger.info("✓ Saved: plots/04_user_activity.png")


def plot_user_item_heatmap(interactions, users, items):
    """Generate user-item interaction heatmap"""
    logger.info("Generating user-item interaction heatmap...")

    # Calculate activity and popularity for sampling
    user_activity = interactions.groupby('user_id').size().reset_index(name='interaction_count')
    item_popularity = interactions.groupby('item_id').size().reset_index(name='interaction_count')

    # Sample top users and items
    top_users = user_activity.nlargest(20, 'interaction_count')['user_id'].values
    top_items_list = item_popularity.nlargest(20, 'interaction_count')['item_id'].values

    interaction_matrix = interactions[interactions['user_id'].isin(top_users) & interactions['item_id'].isin(top_items_list)].copy()
    interaction_matrix['weight'] = interaction_matrix.apply(lambda row:
        float(row['rating']) if row['event_type'] == 'rating' and pd.notna(row['rating'])
        else {'view': 1.0, 'cart': 3.0, 'purchase': 5.0}.get(row['event_type'], 0.0), axis=1)

    # Create pivot table
    pivot_table = interaction_matrix.pivot_table(index='user_id', columns='item_id', values='weight', fill_value=0)

    fig, ax = plt.subplots(figsize=(16, 10))
    sns.heatmap(pivot_table, cmap='YlOrRd', cbar_kws={'label': 'Interaction Weight'}, ax=ax, linewidths=0.5, linecolor='white')
    ax.set_title('User-Item Interaction Heatmap (Top 20 Users × Top 20 Items)', fontsize=13, fontweight='bold')
    ax.set_xlabel('Item ID', fontsize=11, fontweight='bold')
    ax.set_ylabel('User ID', fontsize=11, fontweight='bold')
    plt.tight_layout()
    plt.savefig('plots/05_user_item_heatmap.png', dpi=300, bbox_inches='tight')
    plt.close()
    logger.info("✓ Saved: plots/05_user_item_heatmap.png")


def plot_feature_distributions(user_features, item_features):
    """Generate feature distribution plots"""
    logger.info("Generating feature distribution plots...")

    fig, axes = plt.subplots(2, 2, figsize=(15, 10))

    # User feature activity count distribution
    axes[0, 0].hist(user_features['activity_count'], bins=25, color='steelblue', edgecolor='black', alpha=0.7)
    axes[0, 0].set_xlabel('Activity Count', fontsize=11, fontweight='bold')
    axes[0, 0].set_ylabel('Number of Users', fontsize=11, fontweight='bold')
    axes[0, 0].set_title('User Activity Count Distribution', fontsize=12, fontweight='bold')
    axes[0, 0].grid(axis='y', alpha=0.3)

    # User average rating distribution
    axes[0, 1].hist(user_features['avg_rating'], bins=25, color='lightcoral', edgecolor='black', alpha=0.7)
    axes[0, 1].set_xlabel('Average Rating', fontsize=11, fontweight='bold')
    axes[0, 1].set_ylabel('Number of Users', fontsize=11, fontweight='bold')
    axes[0, 1].set_title('User Average Rating Distribution', fontsize=12, fontweight='bold')
    axes[0, 1].grid(axis='y', alpha=0.3)

    # Item popularity distribution
    axes[1, 0].hist(item_features['popularity'], bins=25, color='seagreen', edgecolor='black', alpha=0.7)
    axes[1, 0].set_xlabel('Popularity (Interaction Count)', fontsize=11, fontweight='bold')
    axes[1, 0].set_ylabel('Number of Items', fontsize=11, fontweight='bold')
    axes[1, 0].set_title('Item Popularity Distribution', fontsize=12, fontweight='bold')
    axes[1, 0].grid(axis='y', alpha=0.3)

    # Price distribution by category
    for category in item_features['category'].unique():
        cat_prices = item_features[item_features['category'] == category]['price']
        axes[1, 1].hist(cat_prices, bins=15, alpha=0.5, label=category, edgecolor='black')
    axes[1, 1].set_xlabel('Price', fontsize=11, fontweight='bold')
    axes[1, 1].set_ylabel('Frequency', fontsize=11, fontweight='bold')
    axes[1, 1].set_title('Price Distribution by Category', fontsize=12, fontweight='bold')
    axes[1, 1].legend(fontsize=9)
    axes[1, 1].grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.savefig('plots/06_feature_distributions.png', dpi=300, bbox_inches='tight')
    plt.close()
    logger.info("✓ Saved: plots/06_feature_distributions.png")


def main():
    """Main execution function"""
    logger.info("="*60)
    logger.info("Data Preparation & EDA - Plot Generation Script")
    logger.info("="*60)

    # Ensure plot directory
    ensure_plot_dir()

    # Load data
    logger.info("\n[1/8] Loading raw data...")
    users, items, interactions = load_raw_data()
    logger.info(f"  Users: {len(users)}, Items: {len(items)}, Interactions: {len(interactions)}")

    # Validate data
    logger.info("\n[2/8] Running data validation...")
    validation_report = validate_all()
    logger.info(f"  Validation complete")

    # Generate plots
    logger.info("\n[3/8] Generating event type distribution...")
    plot_event_type_distribution(interactions)

    logger.info("\n[4/8] Generating rating distribution...")
    plot_rating_distribution(interactions)

    logger.info("\n[5/8] Generating item popularity analysis...")
    plot_item_popularity(interactions, items)

    logger.info("\n[6/8] Generating user activity analysis...")
    plot_user_activity(interactions)

    logger.info("\n[7/8] Generating user-item interaction heatmap...")
    plot_user_item_heatmap(interactions, users, items)

    # Build features
    logger.info("\n[8/8] Building features and generating distributions...")
    user_features, item_features = build_basic_features()
    plot_feature_distributions(user_features, item_features)

    # Build interaction matrix
    interaction_matrix = build_interaction_matrix()

    # Summary
    logger.info("\n" + "="*60)
    logger.info("SUMMARY")
    logger.info("="*60)
    logger.info(f"✓ All plots generated successfully!")
    logger.info(f"✓ Plots saved to: {Path('plots').absolute()}")
    logger.info(f"✓ User features: {user_features.shape}")
    logger.info(f"✓ Item features: {item_features.shape}")
    logger.info(f"✓ Interaction matrix: {interaction_matrix.shape}")
    logger.info("="*60 + "\n")


if __name__ == "__main__":
    main()
