---
title: "Granular recovery from the DR site: getting files back without a failover"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/granular-recovery-cover-en.png
tags: disasterrecovery, proxmox, kvm, ransomware
---

Most recoveries are not disasters. Someone deletes a folder on a file server, a bad deploy overwrites a config file, a script truncates a log that an auditor now wants, ransomware encrypts one share before it is stopped. The site is fine. The VM is running. You need a handful of files back, as they were a few minutes ago.

DR tools are built for the big day, so they tend to offer big answers: fail the VM over, or restore the whole VM from a point. Backup tools have file restore, but their newest copy is usually last night's. KVMDR's granular recovery sits between the two: it reads files straight out of the recovery points at the DR site, seconds old or weeks old, and puts them where you need them, without a failover, without booting anything, and without touching production.

Watch the walkthrough first if you prefer video:

[![How to Use Advanced Granular Recovery in KVMDR](https://img.youtube.com/vi/Sb7iCRZjsl8/hqdefault.jpg)](https://youtu.be/Sb7iCRZjsl8)

[How to Use Advanced Granular Recovery in KVMDR (YouTube)](https://youtu.be/Sb7iCRZjsl8)

![Granular recovery in three steps: pick a point, mount it read only at the DR site, then download the files or restore them to the original folder or another machine](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/granular-recovery-flow.png)

## Why the DR copy is the right place to restore from

KVMDR replicates continuously, so the DR site holds recovery points about 5 seconds apart across a 30 day window. That changes what a file restore can do. With nightly backups, a file deleted at 4 pm comes back as it was at midnight, and the day's work is gone. With recovery points seconds apart, you pick the moment just before the mistake and get the file as it was then.

It also keeps the work away from production. Everything happens on the DR host, against the DR copy. The production VM keeps running, and replication keeps running too, so protection never pauses while you look for a file.

## Step one: pick a point

Open Recover, choose Granular Recovery, pick the consistency group and tick the VMs you want. Several VMs can be mounted at once, each at its own point. That matters when an incident touched more than one machine: an application server at one moment, its file share at another.

For each VM you choose Latest, or any moment inside the retention window. Long term archive points (monthly or yearly tiers, if you keep them) can be browsed too, with a plain language search to find files inside a point when the tree is large.

## Step two: mount it read only

KVMDR mounts the chosen point read only on the DR host. Nothing boots. The DR copy itself is never written, and the mount is thrown away when you finish, so nothing is left behind on the DR host. It works the same whichever storage the DR site uses: LVM thin, thick LVM or ZFS.

The Browse panel lists every filesystem it could open, Linux and Windows alike, and opens on the largest, normally the root filesystem. Partitions it cannot open, such as swap or encrypted volumes (LUKS, BitLocker), are listed with the reason, so you know what you are not seeing rather than wondering.

A point taken from a running VM can still hold its newest changes in the filesystem journal. KVMDR replays the journal (ext4, XFS) onto a throwaway layer as it mounts the point, so Browse shows everything the VM had committed at that moment. Where a replay is not possible, the partition is still mounted and marked as such.

A forgotten mount would hold the point in place for no reason, so every mount unmounts itself after 15 minutes without activity. Any browse or download resets the timer, and the panel shows the time left.

## Step three: get the files back

There are three ways out, depending on where the files need to go.

**Download.** Click a file to save it, a folder to get it as a tar.gz, or tick several entries and download them together. This needs nothing inside the VM and suits an auditor's request, a quick comparison, or a copy for someone else.

**Restore to the original folder.** Files go straight back into the running VM, to the folder they came from. KVMDR writes them through the QEMU guest agent where the agent allows it. Where it does not (RHEL, AlmaLinux and Rocky block guest file access by default), it uses the guest's own login instead: SSH for Linux, WinRM over HTTPS for Windows. That login is used for that one restore and never stored.

On Windows, KVMDR finds the drive of each recovered NTFS partition in the running VM by its volume serial number, so a file from C:\Users goes back to C:\Users even if the drive letters are not obvious from the DR side. Each file is written under a temporary name and then moved over the original. A file Windows has open and locked is left alone and listed as skipped, so a restore never fights a running application.

**Restore to another machine.** Sometimes the original VM is the last place you want the files: it is still under investigation, or you want to compare before overwriting. Files can go to any running VM or container on a KVMDR host, protected or not, or to any Linux or Windows machine you can sign in to by address. The other machine does not use a protected VM slot. The job log and audit record name the VM the files came from and the machine they went to.

## Where this fits in a DR plan

**Ransomware.** When one share or one VM is hit, a full failover is often more than the incident needs. Mount a point from just before the encryption started, browse it to confirm the files are clean, and restore those folders, to the original VM once it is cleaned up, or to a clean machine in the meantime. The rest of the estate keeps running and keeps replicating.

**Human error.** Deleted folders, overwritten spreadsheets, a config file edited one too many times. Seconds between points means the version you get back is the one from just before the mistake, not from last night.

**Proving recoverability.** When an auditor asks to see a restore rather than a policy, pulling a file from a recovery point, with a job log naming the source and the target, is quick and repeatable evidence that sits alongside full simulation tests.

**After a failover.** Granular recovery also works in the failback direction, so files can still be pulled from recovery points once a VM has failed over.

## A note on the guest agent

Restoring into a running VM through the QEMU guest agent is convenient, but the agent runs as root (SYSTEM on Windows) and, without an allow list, lets the host run programs and write files inside the VM. For discovery KVMDR needs only a few informational agent commands. If you would rather not leave file access open, lock the agent down with an allow list and let restores use the guest login instead. Browse and Download never need anything inside the VM.

## The short version

Granular recovery turns the DR site into the quickest place to get a file back. Pick any point from the last 30 days, seconds apart, or an archive point. Mount it read only on the DR host, with production and replication untouched. Then download the files, put them back in their original folder in the running VM, or send them to another machine. No failover, no full VM restore, nothing left behind.

[Watch the walkthrough on YouTube](https://youtu.be/Sb7iCRZjsl8), or see more how to videos on the [KVMDR community page](https://kvmdr.ai/community.html).
