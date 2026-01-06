import type {ReactNode} from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import Heading from '@theme/Heading';

import styles from './index.module.css';

function HomepageHeader() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <header className={clsx('hero hero--primary', styles.heroBanner)}>
      <div className="container">
        <div className={styles.heroContent}>
          <Heading as="h1" className={clsx('hero__title', styles.mainTitle)}>
            {siteConfig.title}
          </Heading>
          <p className={clsx('hero__subtitle', styles.subtitle)}>
            {siteConfig.tagline}
          </p>
          <div className={styles.authorInfo}>
            <p className={styles.authorText}>An AI-native technical book on Physical AI systems, embodied intelligence, humanoid robotics, and integrated RAG-based learning support</p>
          </div>
          <div className={styles.buttons}>
            <Link
              className="button button--secondary button--lg"
              to="/docs/intro">
              Read the Book - 5min ⏱️
            </Link>
            <Link
              className="button button--primary button--lg margin-left--md"
              to="/docs/quarter-overview">
              Start Learning
            </Link>
          </div>
        </div>
      </div>
    </header>
  );
}

export default function Home(): ReactNode {
  const {siteConfig} = useDocusaurusContext();
  return (
    <Layout
      title={`Physical AI & Humanoid Robotics Book`}
      description="An AI-native technical book on Physical AI systems, embodied intelligence, humanoid robotics, and integrated RAG-based learning support">
      <HomepageHeader />
      <main>
        <section className={styles.featuresSection}>
          <div className="container">
            <div className="row">
              <div className="col col--4">
                <div className="text--center padding-horiz--md">
                  <Heading as="h3">Module 1: ROS 2</Heading>
                  <p>Robotic Nervous System - Learn the foundation of robotic software development</p>
                </div>
              </div>
              <div className="col col--4">
                <div className="text--center padding-horiz--md">
                  <Heading as="h3">Module 2: Digital Twins</Heading>
                  <p>Gazebo & Unity - Create realistic simulation environments for robotics</p>
                </div>
              </div>
              <div className="col col--4">
                <div className="text--center padding-horiz--md">
                  <Heading as="h3">Module 3: AI-Robot Brain</Heading>
                  <p>NVIDIA Isaac - Build intelligent control systems for robots</p>
                </div>
              </div>
            </div>
          </div>
        </section>
      </main>
    </Layout>
  );
}
