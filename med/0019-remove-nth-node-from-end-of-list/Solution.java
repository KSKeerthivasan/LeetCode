/**
 * Definition for singly-linked list.
 * public class ListNode {
 *     int val;
 *     ListNode next;
 *     ListNode() {}
 *     ListNode(int val) { this.val = val; }
 *     ListNode(int val, ListNode next) { this.val = val; this.next = next; }
 * }
 */
class Solution {
    public ListNode removeNthFromEnd(ListNode head, int n) {
        ListNode curr = head;
        int len=0;
        while(curr!=null){
            len++;
            curr=curr.next;
        }

        // if(len==1 && n==1){
        //     return null;
        // }
        int target=len-n;
        if(target==0){
            return head.next;
        }
        int len1=0;
        curr=head;
        while(curr!=null){

            len1++;
            if(len1==target){
                curr.next=curr.next.next;
                continue;
            }
            curr=curr.next;
        }
        return head;

    }
}
